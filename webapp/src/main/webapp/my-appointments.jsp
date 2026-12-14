<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:if test="${requestScope.patient == null}">
    <c:redirect url="/my-appointments" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Appointments - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="container">
    <div class="card doctor-banner">
        <div>
            <h1>My Appointments</h1>
            <p class="subtitle" style="margin-bottom: 0;">
                <strong><c:out value="${patient.name}" /></strong>
                &middot; Insurance:
                <strong>
                    <c:choose>
                        <c:when test="${not empty patient.insurancePlanCode}">
                            <c:out value="${patient.insurancePlanCode}" />
                        </c:when>
                        <c:otherwise>None</c:otherwise>
                    </c:choose>
                </strong>
                &middot; Completed Visits: <strong><c:out value="${patient.completedVisits}" /></strong>
            </p>
        </div>
        <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Book New Appointment</a>
    </div>

    <c:if test="${not empty param.cancelled}">
        <div class="alert alert-success">
            Appointment #<c:out value="${param.cancelled}" /> has been cancelled and its slot has been released.
        </div>
    </c:if>

    <c:if test="${not empty param.rescheduled}">
        <div class="alert alert-success">
            Appointment #<c:out value="${param.rescheduled}" /> has been rescheduled to your new time slot.
        </div>
    </c:if>

    <c:choose>
        <c:when test="${empty appointments}">
            <div class="empty-state">
                You have no appointments yet.
                <div style="margin-top: 1rem;">
                    <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Browse Doctors</a>
                </div>
            </div>
        </c:when>
        <c:otherwise>
            <div class="table-wrap">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Doctor</th>
                            <th>Date &amp; Time</th>
                            <th>Reason</th>
                            <th>Status</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        <c:forEach var="appt" items="${appointments}">
                            <tr>
                                <td><strong>#<c:out value="${appt.appointmentId}" /></strong></td>
                                <td>
                                    <c:choose>
                                        <c:when test="${not empty appt.doctorName}">
                                            <strong><c:out value="${appt.doctorName}" /></strong>
                                            <div class="hint" style="margin-top: 0;">
                                                <c:out value="${appt.doctorSpecialty}" />
                                                <c:if test="${not empty appt.doctorRoom}">
                                                    &middot; Room <c:out value="${appt.doctorRoom}" />
                                                </c:if>
                                            </div>
                                        </c:when>
                                        <c:otherwise>
                                            Doctor #<c:out value="${appt.doctorId}" />
                                        </c:otherwise>
                                    </c:choose>
                                </td>
                                <td>
                                    <c:choose>
                                        <c:when test="${not empty appt.slotDate}">
                                            <strong><c:out value="${appt.slotDate}" /></strong>
                                            <div class="hint" style="margin-top: 0;"><c:out value="${appt.startTime}" /></div>
                                        </c:when>
                                        <c:otherwise>
                                            Slot #<c:out value="${appt.slotId}" />
                                        </c:otherwise>
                                    </c:choose>
                                </td>
                                <td><c:out value="${appt.reason}" /></td>
                                <td>
                                    <c:choose>
                                        <c:when test="${appt.status == 'CONFIRMED'}">
                                            <span class="badge">CONFIRMED</span>
                                        </c:when>
                                        <c:when test="${appt.status == 'COMPLETED'}">
                                            <span class="badge badge-success">COMPLETED</span>
                                        </c:when>
                                        <c:otherwise>
                                            <span class="badge badge-danger"><c:out value="${appt.status}" /></span>
                                        </c:otherwise>
                                    </c:choose>
                                </td>
                                <td>
                                    <c:choose>
                                        <c:when test="${appt.status == 'CONFIRMED'}">
                                            <div class="inline-actions">
                                                <a class="btn btn-secondary btn-sm"
                                                   href="${pageContext.request.contextPath}/reschedule?appointment_id=${appt.appointmentId}">
                                                    Reschedule
                                                </a>
                                                <form class="inline-form" method="post"
                                                      action="${pageContext.request.contextPath}/cancel"
                                                      onsubmit="return confirm('Cancel appointment #${appt.appointmentId}?');">
                                                    <input type="hidden" name="appointment_id" value="${appt.appointmentId}">
                                                    <button type="submit" class="btn btn-danger btn-sm">Cancel</button>
                                                </form>
                                            </div>
                                        </c:when>
                                        <c:otherwise>
                                            <span class="hint" style="margin-top: 0;">&mdash;</span>
                                        </c:otherwise>
                                    </c:choose>
                                </td>
                            </tr>
                        </c:forEach>
                    </tbody>
                </table>
            </div>
        </c:otherwise>
    </c:choose>
</main>
</body>
</html>
