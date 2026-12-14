package com.medibook.model;

import com.google.gson.annotations.SerializedName;

import java.util.Collections;
import java.util.List;

/**
 * Response from Patient Service GET /api/patients/{patient_id}/appointments.
 */
public class PatientAppointments {

    @SerializedName("patient_id")
    private int patientId;

    private String name;
    private String email;
    private String phone;

    @SerializedName("insurance_plan_code")
    private String insurancePlanCode;

    @SerializedName("completed_visits")
    private int completedVisits;

    private List<AppointmentItem> appointments;

    public int getPatientId() {
        return patientId;
    }

    public String getName() {
        return name;
    }

    public String getEmail() {
        return email;
    }

    public String getPhone() {
        return phone;
    }

    public String getInsurancePlanCode() {
        return insurancePlanCode;
    }

    public int getCompletedVisits() {
        return completedVisits;
    }

    public List<AppointmentItem> getAppointments() {
        return appointments == null ? Collections.emptyList() : appointments;
    }
}
