package medibook;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonParser;

import java.net.ConnectException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.http.HttpTimeoutException;
import java.time.Duration;

public final class ApiClient {
    public record Result(int status, JsonElement body, boolean unavailable) {}

    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(3))
            .build();
    private static final Gson GSON = new GsonBuilder().serializeNulls().create();

    private Result send(String method, String url, JsonElement body) {
        try {
            HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(url))
                    // Aggregated service calls (for example, a quote that checks
                    // doctor, patient, and billing data) can take longer than a
                    // single service-to-service timeout.
                    .timeout(Duration.ofSeconds(15))
                    .header("Content-Type", "application/json");
            if ("GET".equals(method)) {
                builder.GET();
            } else {
                builder.method(
                        method,
                        body == null
                                ? HttpRequest.BodyPublishers.noBody()
                                : HttpRequest.BodyPublishers.ofString(GSON.toJson(body))
                );
            }
            HttpResponse<String> response = CLIENT.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            JsonElement parsed;
            try {
                parsed = JsonParser.parseString(response.body());
            } catch (Exception e) {
                parsed = JsonNull.INSTANCE;
            }
            return new Result(response.statusCode(), parsed, false);
        } catch (ConnectException | HttpTimeoutException e) {
            return new Result(503, JsonNull.INSTANCE, true);
        } catch (Exception e) {
            return new Result(503, JsonNull.INSTANCE, true);
        }
    }

    public Result get(String url) {
        return send("GET", url, null);
    }

    public Result post(String url, JsonElement body) {
        return send("POST", url, body);
    }

    public Result put(String url, JsonElement body) {
        return send("PUT", url, body);
    }
}
