package com.medibook.config;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

/**
 * Centralized configuration loaded from config.properties.
 * Keeps team number T and all microservice URLs in one place.
 */
public final class Config {

    private static final Properties PROPS = new Properties();

    static {
        try (InputStream in = Config.class.getClassLoader().getResourceAsStream("config.properties")) {
            if (in != null) {
                PROPS.load(in);
            }
        } catch (IOException e) {
            throw new ExceptionInInitializerError("Failed to load config.properties: " + e.getMessage());
        }
    }

    private Config() {
    }

    public static int getTeamNumber() {
        return Integer.parseInt(PROPS.getProperty("team.number", "1").trim());
    }

    public static String getClinicName() {
        return "MediBook-" + getTeamNumber();
    }

    public static String getAppointmentServiceUrl() {
        return getUrl("APPOINTMENT_SERVICE_URL", "service.appointment.url", "http://127.0.0.1:5001");
    }

    public static String getDoctorServiceUrl() {
        return getUrl("DOCTOR_SERVICE_URL", "service.doctor.url", "http://127.0.0.1:5002");
    }

    public static String getBillingServiceUrl() {
        return getUrl("BILLING_SERVICE_URL", "service.billing.url", "http://127.0.0.1:5003");
    }

    public static String getPatientServiceUrl() {
        return getUrl("PATIENT_SERVICE_URL", "service.patient.url", "http://127.0.0.1:5004");
    }

    public static String getNotificationServiceUrl() {
        return getUrl("NOTIFICATION_SERVICE_URL", "service.notification.url", "http://127.0.0.1:5005");
    }

    public static int getTimeoutSeconds() {
        return Integer.parseInt(PROPS.getProperty("http.timeout.seconds", "3").trim());
    }

    private static String getUrl(String envKey, String propKey, String defaultValue) {
        String env = System.getenv(envKey);
        if (env != null && !env.isBlank()) {
            return stripTrailingSlash(env.trim());
        }
        return stripTrailingSlash(PROPS.getProperty(propKey, defaultValue).trim());
    }

    private static String stripTrailingSlash(String url) {
        return url.endsWith("/") ? url.substring(0, url.length() - 1) : url;
    }
}
