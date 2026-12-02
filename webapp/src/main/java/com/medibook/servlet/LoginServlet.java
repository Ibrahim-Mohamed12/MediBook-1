package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.medibook.config.Config;
import com.medibook.util.ApiClient;
import com.medibook.util.ServletHelper;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/**
 * Handles patient login by calling Patient Service POST /api/patients/login
 * and storing patient_id in HttpSession.
 */
@WebServlet("/login")
public class LoginServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        ServletHelper.setCommonAttributes(req);
        req.getRequestDispatcher("/login.jsp").forward(req, resp);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        String email = req.getParameter("email") == null ? "" : req.getParameter("email").trim();
        String password = req.getParameter("password") == null ? "" : req.getParameter("password");

        Map<String, String> payload = new HashMap<>();
        payload.put("email", email);
        payload.put("password", password);

        String url = Config.getPatientServiceUrl() + "/api/patients/login";
        String backUrl = req.getContextPath() + "/login.jsp";

        try {
            ApiClient.ApiResponse apiResp = ApiClient.post(url, payload);
            if (!apiResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apiResp, backUrl, "Back to Login");
                return;
            }

            JsonObject json = JsonParser.parseString(apiResp.getBody()).getAsJsonObject();
            int patientId = json.get("patient_id").getAsInt();
            String patientName = json.has("name") && !json.get("name").isJsonNull()
                    ? json.get("name").getAsString()
                    : "Patient";

            HttpSession session = req.getSession(true);
            session.setAttribute("patient_id", patientId);
            session.setAttribute("patient_name", patientName);

            resp.sendRedirect(req.getContextPath() + "/doctors");
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Back to Login");
        } catch (Exception e) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_GATEWAY,
                    "INVALID_RESPONSE",
                    "Received an unexpected response from the Patient Service.",
                    backUrl,
                    "Back to Login"
            );
        }
    }
}
