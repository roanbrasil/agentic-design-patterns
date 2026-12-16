package com.agents.patterns.operations;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;

/**
 * Pattern: AI Gateway
 * Provides a centralized control plane for agent LLM calls with per-tenant
 * rate limiting, response caching, and automatic provider failover.
 */
public class AiGateway {

    public record Provider(String name, Function<String, String> handler) {}

    public record GatewayResponse(String providerUsed, String content, boolean fromCache) {}

    private final int maxRequestsPerTenant;
    private final List<Provider> providers = new ArrayList<>();
    private final Map<String, Integer> tenantRequestCounts = new ConcurrentHashMap<>();
    private final Map<String, String> responseCache = new ConcurrentHashMap<>();

    public AiGateway(int maxRequestsPerTenant) {
        this.maxRequestsPerTenant = maxRequestsPerTenant;
    }

    public void registerProvider(String name, Function<String, String> handler) {
        providers.add(new Provider(name, handler));
    }

    public GatewayResponse complete(String tenantId, String prompt) {
        int currentCount = tenantRequestCounts.getOrDefault(tenantId, 0);
        if (currentCount >= maxRequestsPerTenant) {
            throw new IllegalStateException("Rate limit exceeded for tenant: " + tenantId);
        }
        tenantRequestCounts.put(tenantId, currentCount + 1);

        String cacheKey = tenantId + "::" + prompt;
        String cached = responseCache.get(cacheKey);
        if (cached != null) {
            return new GatewayResponse("cache", cached, true);
        }

        RuntimeException lastError = null;
        for (Provider provider : providers) {
            try {
                String result = provider.handler().apply(prompt);
                responseCache.put(cacheKey, result);
                return new GatewayResponse(provider.name(), result, false);
            } catch (RuntimeException ex) {
                lastError = ex;
            }
        }
        throw new IllegalStateException("All providers failed", lastError);
    }
}
