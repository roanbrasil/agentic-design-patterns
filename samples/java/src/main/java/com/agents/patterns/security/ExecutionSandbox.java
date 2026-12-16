package com.agents.patterns.security;

import java.time.Duration;
import java.util.Set;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

/**
 * Pattern: Execution Sandbox
 * Isolates untrusted agent operations behind explicit command allowlists,
 * execution timeouts, and output-size caps to contain blast radius.
 */
public class ExecutionSandbox {

    public record SandboxPolicy(Set<String> allowedCommands, Duration timeout, int maxOutputChars) {}

    public record SandboxResult(boolean allowed, boolean timedOut, String output, String denialReason) {}

    private final SandboxPolicy policy;

    public ExecutionSandbox(SandboxPolicy policy) {
        this.policy = policy;
    }

    public SandboxResult run(String command, Callable<String> action) {
        if (!policy.allowedCommands().contains(command)) {
            return new SandboxResult(false, false, "",
                    "Command '" + command + "' is not permitted by sandbox policy");
        }

        ExecutorService executor = Executors.newSingleThreadExecutor();
        try {
            Future<String> future = executor.submit(action);
            String rawOutput = future.get(policy.timeout().toMillis(), TimeUnit.MILLISECONDS);
            String safeOutput = rawOutput == null ? "" : rawOutput;
            if (safeOutput.length() > policy.maxOutputChars()) {
                safeOutput = safeOutput.substring(0, policy.maxOutputChars()) + "...[TRUNCATED]";
            }
            return new SandboxResult(true, false, safeOutput, null);
        } catch (TimeoutException e) {
            return new SandboxResult(true, true, "", "Execution exceeded sandbox timeout");
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return new SandboxResult(true, false, "", "Execution interrupted");
        } catch (ExecutionException e) {
            return new SandboxResult(true, false, "",
                    "Execution failed: " + e.getCause().getMessage());
        } finally {
            executor.shutdownNow();
        }
    }
}
