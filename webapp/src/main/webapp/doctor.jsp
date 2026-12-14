<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:if test="${requestScope.doctors == null}">
    <c:redirect url="/doctor-dashboard" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doctor Dashboard - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="container">
    <h1>Doctor Dashboard</h1>
    <p class="subtitle">Select a doctor and date to view that day's appointments and mark visits completed.</p>

    <c:if test="${not empty param.completed}">
        <div class="alert alert-success">
            Appointment #<c:out value="${param.completed}" /> has been marked as COMPLETED.
        </div>
    </c:if>

    <form class="filter-bar" method="get" action="${pageContext.request.contextPath}/doctor-dashboard">
        <div class="form-group">
            <label for="doctor_id">Doctor</label>
            <select id="doctor_id" name="doctor_id" required>
                <option value="">-- Choose a doctor --</option>
                <c:forEach var="doc" items="${doctors}">
                    <option value="${doc.doctorId}"
                            <c:if test="${doc.doctorId == selectedDoctorId}">selected</c:if>>
                        <c:out value="${doc.name}" /> (<c:out value="${doc.specialty}" />)
                    </option>
                </c:forEach>
            </select>
        </div>

        <div class="form-group">
            <label for="date">Date</label>
            <input type="date" id="date" name="date" required value="<c:out value='${selectedDate}' />">
        </div>

        <button type="submit" class="btn btn-primary">View Schedule</button>
    </form>

    <c:if test="${searched}">
        <c:if test="${selectedDoctor != null}">
            <p class="subtitle">
                Schedule for <strong><c:out value="${selectedDoctor.name}" /></strong>
                (Room <c:out value="${selectedDoctor.room}" />) on <strong><c:out value="${selectedDate}" /></strong>.
            </p>
        </c:if>

        <c:choose>
            <c:when test="${empty appointments}">
                <div class="empty-state">
                    No appointments scheduled for this doctor on <strong><c:out value="${selectedDate}" /></strong>.
                </div>
            </c:when>
            <c:otherwise>
                <div class="table-wrap">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Time</th>
                                <th>Patient</th>
                                <th>Reason</th>
                                <th>Status</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <c:forEach var="appt" items="${appointments}">
                                <tr>
                                    <td><strong>#<c:out value="${appt.appointmentId}" /></strong></td>
                                    <td><strong><c:out value="${appt.startTime}" /></strong></td>
                                    <td><c:out value="${appt.patientName}" /></td>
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
                                                <form class="inline-form" method="post"
                                                      action="${pageContext.request.contextPath}/complete">
                                                    <input type="hidden" name="appointment_id" value="${appt.appointmentId}">
                                                    <input type="hidden" name="doctor_id" value="${selectedDoctorId}">
                                                    <input type="hidden" name="date" value="<c:out value='${selectedDate}' />">
                                                    <button type="submit" class="btn btn-primary btn-sm">Mark completed</button>
                                                </form>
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
    </c:if>
</main>
</body>
</html>
