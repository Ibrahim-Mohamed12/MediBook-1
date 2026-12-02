package com.medibook.util;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.medibook.config.Config;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

/**
 * Wrapper around java.net.http.HttpClient and Gson for calling Flask microservices.
 */
public final class ApiClient {

    public static final String SERVICE_DOWN_MESSAGE =
            "This service is temporarily unavailable, please try again";

    private static final Gson GSON = new Gson();
    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(Config.getTimeoutSeconds()))
            .build();

    private ApiClient() {
    }

    public static Gson gson() {
        return GSON;
    }

    public static ApiResponse get(String url) throws ServiceUnavailableException {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(Config.getTimeoutSeconds()))
                .header("Accept", "application/json")
                .GET()
                .build();
        return send(request);
    }

    public static ApiResponse post(String url, Object bodyObj) throws ServiceUnavailableException {
        String json = GSON.toJson(bodyObj);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(Config.getTimeoutSeconds()))
                .header("Content-Type", "application/json")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json))
                .build();
        return send(request);
    }

    public static ApiResponse put(String url, Object bodyObj) throws ServiceUnavailableException {
        String json = bodyObj == null ? "" : GSON.toJson(bodyObj);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(Config.getTimeoutSeconds()))
                .header("Content-Type", "application/json")
                .header("Accept", "application/json")
                .PUT(HttpRequest.BodyPublishers.ofString(json))
                .build();
        return send(request);
    }

    private static ApiResponse send(HttpRequest request) throws ServiceUnavailableException {
        try {
            HttpResponse<String> response = CLIENT.send(request, HttpResponse.BodyHandlers.ofString());
            return new ApiResponse(response.statusCode(), response.body());
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new ServiceUnavailableException(SERVICE_DOWN_MESSAGE, e);
        } catch (IOException e) {
            throw new ServiceUnavailableException(SERVICE_DOWN_MESSAGE, e);
        }
    }

    public static class ServiceUnavailableException extends Exception {
        public ServiceUnavailableException(String message, Throwable cause) {
            super(message, cause);
        }
    }

    public static final class ApiResponse {
        private final int statusCode;
        private final String body;

        public ApiResponse(int statusCode, String body) {
            this.statusCode = statusCode;
            this.body = body == null ? "" : body;
        }

        public int getStatusCode() {
            return statusCode;
        }

        public String getBody() {
            return body;
        }

        public boolean isSuccess() {
            return statusCode >= 200 && statusCode < 300;
        }

        public String extractErrorMessage() {
            try {
                JsonElement root = JsonParser.parseString(body);
                if (root != null && root.isJsonObject()) {
                    JsonObject obj = root.getAsJsonObject();
                    if (obj.has("error") && obj.get("error").isJsonObject()) {
                        JsonObject err = obj.getAsJsonObject("error");
                        if (err.has("message") && !err.get("message").isJsonNull()) {
                            return err.get("message").getAsString();
                        }
                    }
                }
            } catch (Exception ignored) {
                // Fall back to generic message if body is not valid JSON
            }
            if (statusCode == 503) {
                return SERVICE_DOWN_MESSAGE;
            }
            return "Request failed with status " + statusCode + ".";
        }

        public String extractErrorCode() {
            try {
                JsonElement root = JsonParser.parseString(body);
                if (root != null && root.isJsonObject()) {
                    JsonObject obj = root.getAsJsonObject();
                    if (obj.has("error") && obj.get("error").isJsonObject()) {
                        JsonObject err = obj.getAsJsonObject("error");
                        if (err.has("code") && !err.get("code").isJsonNull()) {
                            return err.get("code").getAsString();
                        }
                    }
                }
            } catch (Exception ignored) {
                // Ignore malformed JSON
            }
            return "ERROR_" + statusCode;
        }
    }
}
