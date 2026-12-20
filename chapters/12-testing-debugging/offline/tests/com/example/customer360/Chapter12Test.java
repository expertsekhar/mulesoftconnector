package com.example.customer360;

import java.net.*;
import java.net.http.*;
import java.time.Duration;

/** Real JDK HTTP client against the local fixture, not a Mule HTTP transport. */
public final class Chapter12Test {
    private static int passed;
    private static void check(boolean ok, String name) {
        if (!ok) throw new AssertionError(name);
        passed++;
        System.out.println("PASS ch12: " + name);
    }

    public static void main(String[] args) throws Exception {
        var repository = new CustomerRepository();
        check("C1001".equals(repository.find("C1001").getCustomerId()), "repository id");
        check("ACTIVE".equals(repository.find("C1001").getStatus()), "repository status");
        check(repository.list().size() == 2, "repository list");
        try {
            repository.find(" ");
            throw new AssertionError("blank id accepted");
        } catch (InvalidCustomerIdException expected) { check(true, "typed blank ID exception"); }
        try {
            repository.find("C9999");
            throw new AssertionError("unknown id accepted");
        } catch (CustomerNotFoundException expected) { check(true, "typed missing ID exception"); }

        URI base = URI.create(args[0]);
        if (!"http".equals(base.getScheme()) || !"127.0.0.1".equals(base.getHost())
                || base.getPort() < 1 || base.getUserInfo() != null)
            throw new IllegalArgumentException("Expected loopback fixture");
        HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(2))
                .proxy(ProxySelector.of(null)).followRedirects(HttpClient.Redirect.NEVER).build();

        var success = get(client, base, "/C1001");
        check(success.statusCode() == 200, "HTTP success");
        check(success.body().equals("{\"fixture\": true}"), "expected synthetic body");
        String[] paths = {"/invalid", "/C9999", "/quota", "/fault"};
        int[] codes = {400,404,429,503};
        OfflineFailure.Kind[] kinds = {OfflineFailure.Kind.INVALID_PARAMETER, OfflineFailure.Kind.NOT_FOUND,
                OfflineFailure.Kind.RATE_LIMIT, OfflineFailure.Kind.SERVICE_ERROR};
        for (int i = 0; i < codes.length; i++) {
            var response = get(client, base, paths[i]);
            check(response.statusCode() == codes[i], "HTTP status " + codes[i]);
            var mapped = OfflineFailure.fromHttpStatus(response.statusCode());
            check(mapped.kind() == kinds[i], "actual HTTP status mapped " + codes[i]);
            check(!mapped.getMessage().contains("fixture"), "remote response omitted from mapped error " + codes[i]);
            if (codes[i] == 429) {
                check(response.headers().firstValue("Retry-After").orElse("").equals("2"), "rate limit hint received");
                check(!mapped.retryable(), "429 not automatically retried");
            }
        }
        check(get(client, base, "/missing").statusCode() == 404, "unrecognized fixture route");
        check(get(client, base, "/redirect").statusCode() == 302, "redirect not followed");
        System.out.println("Chapter 12 checks passed: " + passed);
    }

    private static HttpResponse<String> get(HttpClient client, URI base, String path) throws Exception {
        return client.send(HttpRequest.newBuilder(base.resolve(path)).timeout(Duration.ofSeconds(2))
                .GET().build(), HttpResponse.BodyHandlers.ofString());
    }
}
