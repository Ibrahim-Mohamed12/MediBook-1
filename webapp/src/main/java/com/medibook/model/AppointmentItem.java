package com.medibook.model;

import com.google.gson.annotations.SerializedName;

/**
 * Represents an appointment returned by Appointment Service or Patient Service,
 * with optional display fields populated from Doctor & Schedule / Patient services.
 */
public class AppointmentItem {

    @SerializedName("appointment_id")
    private int appointmentId;

    @SerializedName("patient_id")
    private int patientId;

    @SerializedName("doctor_id")
    private int doctorId;

    @SerializedName("slot_id")
    private int slotId;

    private String reason;
    private String status;

    @SerializedName("created_at")
    private String createdAt;

    @SerializedName("updated_at")
    private String updatedAt;

    // Returned directly by GET /api/appointments?doctor_id=...&date=...
    @SerializedName("patient_name")
    private String patientName;

    @SerializedName("slot_date")
    private String slotDate;

    @SerializedName("start_time")
    private String startTime;

    // Enriched in MyAppointmentsServlet from Doctor & Schedule Service
    private transient String doctorName;
    private transient String doctorSpecialty;
    private transient String doctorRoom;

    public int getAppointmentId() {
        return appointmentId;
    }

    public int getPatientId() {
        return patientId;
    }

    public int getDoctorId() {
        return doctorId;
    }

    public int getSlotId() {
        return slotId;
    }

    public String getReason() {
        return reason;
    }

    public String getStatus() {
        return status;
    }

    public String getCreatedAt() {
        return createdAt;
    }

    public String getUpdatedAt() {
        return updatedAt;
    }

    public String getPatientName() {
        return patientName;
    }

    public String getSlotDate() {
        return slotDate;
    }

    public void setSlotDate(String slotDate) {
        this.slotDate = slotDate;
    }

    public String getStartTime() {
        return startTime;
    }

    public void setStartTime(String startTime) {
        this.startTime = startTime;
    }

    public String getDoctorName() {
        return doctorName;
    }

    public void setDoctorName(String doctorName) {
        this.doctorName = doctorName;
    }

    public String getDoctorSpecialty() {
        return doctorSpecialty;
    }

    public void setDoctorSpecialty(String doctorSpecialty) {
        this.doctorSpecialty = doctorSpecialty;
    }

    public String getDoctorRoom() {
        return doctorRoom;
    }

    public void setDoctorRoom(String doctorRoom) {
        this.doctorRoom = doctorRoom;
    }
}
