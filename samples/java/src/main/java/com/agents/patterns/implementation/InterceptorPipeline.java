package com.agents.patterns.implementation;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Pattern: Interceptor Pipeline
 * Wraps agent execution with composable before/after interceptors for
 * cross-cutting concerns such as redaction, validation, logging, and
 * response transformation.
 */
public class InterceptorPipeline {

    public static final class Context {
        private String input;
        private String output;
        private boolean aborted;
        private final Map<String, Object> attributes = new HashMap<>();

        public Context(String input) {
            this.input = input;
        }

        public String getInput() { return input; }
        public void setInput(String input) { this.input = input; }
        public String getOutput() { return output; }
        public void setOutput(String output) { this.output = output; }
        public boolean isAborted() { return aborted; }
        public void abortWith(String output) {
            this.output = output;
            this.aborted = true;
        }
        public Map<String, Object> getAttributes() { return attributes; }
    }

    public interface Interceptor {
        default void before(Context ctx) {}
        default void after(Context ctx) {}
    }

    private final List<Interceptor> interceptors = new ArrayList<>();

    public InterceptorPipeline addInterceptor(Interceptor interceptor) {
        interceptors.add(interceptor);
        return this;
    }

    public Context execute(String input, Function<String, String> coreAgent) {
        Context ctx = new Context(input);
        int executedBefore = 0;

        for (Interceptor interceptor : interceptors) {
            interceptor.before(ctx);
            executedBefore++;
            if (ctx.isAborted()) {
                break;
            }
        }

        if (!ctx.isAborted()) {
            ctx.setOutput(coreAgent.apply(ctx.getInput()));
        }

        for (int i = executedBefore - 1; i >= 0; i--) {
            interceptors.get(i).after(ctx);
        }
        return ctx;
    }
}
