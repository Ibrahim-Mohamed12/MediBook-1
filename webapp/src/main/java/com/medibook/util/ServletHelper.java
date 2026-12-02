package com.medibook.util;

import com.medibook.config.Config;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;

/**
 * Shared helpers for forwarding errors cleanly to error.jsp.
 */
public final class ServletHelper {

    private ServletHelper() {
    }

    public static void setCommonAttributes(HttpServletRequest req) {
        req.setAttribute("clinicName", Config.getClinicName());
    }

    public static void forwardError(HttpServletRequest req,
                                    HttpServletResponse resp,
                                    int statusCode,
                                    String errorCode,
                                    String errorMessage,
                                    String backUrl,
                                    String backLabel) throws ServletException, IOException {
        setCommonAttributes(req);
        req.setAttribute("errorStatus", statusCode);
        req.setAttribute("errorCode", errorCode);
        req.setAttribute("errorMessage", errorMessage);
        req.setAttribute("backUrl", backUrl);
        req.setAttribute("backLabel", backLabel);
        resp.setStatus(statusCode);
        req.getRequestDispatcher("/error.jsp").forward(req, resp);
    }

    public static void forwardApiError(HttpServletRequest req,
                                       HttpServletResponse resp,
                                       ApiClient.ApiResponse apiResp,
                                       String backUrl,
                                       String backLabel) throws ServletException, IOException {
        forwardError(
                req,
                resp,
                apiResp.getStatusCode(),
                apiResp.extractErrorCode(),
                apiResp.extractErrorMessage(),
                backUrl,
                backLabel
        );
    }

    public static void forwardServiceDown(HttpServletRequest req,
                                          HttpServletResponse resp,
                                          String backUrl,
                                          String backLabel) throws ServletException, IOException {
        forwardError(
                req,
                resp,
                HttpServletResponse.SC_SERVICE_UNAVAILABLE,
                "SERVICE_UNAVAILABLE",
                ApiClient.SERVICE_DOWN_MESSAGE,
                backUrl,
                backLabel
        );
    }
}
