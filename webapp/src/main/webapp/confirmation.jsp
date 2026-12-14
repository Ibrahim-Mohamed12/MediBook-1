<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:if test="${requestScope.confirmation == null}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Booking Confirmed - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="confirmation-container">
    <div class="card">
        <div class="alert alert-success">
            Your appointment has been booked and confirmed!
        </div>

        <h1>Appointment #<c:out value="${confirmation.appointmentId}" /></h1>
        <p class="subtitle">Please keep this appointment number for your clinic visit.</p>

        <ul class="detail-list">
            <li class="detail-row">
                <span class="detail-label">Appointment Number</span>
                <span class="detail-value">#<c:out value="${confirmation.appointmentId}" /></span>
            </li>
            <li class="detail-row">
                <span class="detail-label">Status</span>
                <span class="detail-value">
                    <span class="badge badge-success"><c:out value="${confirmation.status}" /></span>
                </span>
            </li>
            <c:if test="${confirmation.doctor != null}">
                <li class="detail-row">
                    <span class="detail-label">Doctor</span>
                    <span class="detail-value"><c:out value="${confirmation.doctor.name}" /></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Room</span>
                    <span class="detail-value"><c:out value="${confirmation.doctor.room}" /></span>
                </li>
            </c:if>
            <c:if test="${confirmation.slot != null}">
                <li class="detail-row">
                    <span class="detail-label">Date</span>
                    <span class="detail-value"><c:out value="${confirmation.slot.slotDate}" /></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Time</span>
                    <span class="detail-value"><c:out value="${confirmation.slot.startTime}" /></span>
                </li>
            </c:if>
            <c:if test="${not empty reason}">
                <li class="detail-row">
                    <span class="detail-label">Reason</span>
                    <span class="detail-value"><c:out value="${reason}" /></span>
                </li>
            </c:if>
            <li class="detail-row">
                <span class="detail-label">Notification Status</span>
                <span class="detail-value">
                    <c:choose>
                        <c:when test="${confirmation.notification == 'SENT'}">
                            <span class="badge badge-success">SENT</span>
                        </c:when>
                        <c:otherwise>
                            <span class="badge badge-warning">
                                <c:out value="${empty confirmation.notification ? 'FAILED' : confirmation.notification}" />
                            </span>
                        </c:otherwise>
                    </c:choose>
                </span>
            </li>
            <c:if test="${confirmation.invoice != null}">
                <li class="detail-row">
                    <span class="detail-label">Insurance Covered</span>
                    <span class="detail-value"><c:out value="${confirmation.invoice.formattedInsuranceCovered}" /></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Booking Fee</span>
                    <span class="detail-value"><c:out value="${confirmation.invoice.formattedBookingFee}" /></span>
                </li>
                <li class="detail-row total-row">
                    <span class="detail-label">Total to Pay</span>
                    <span class="detail-value"><c:out value="${confirmation.invoice.formattedTotal}" /></span>
                </li>
            </c:if>
        </ul>

        <c:if test="${confirmation.notification != 'SENT'}">
            <p class="hint" style="margin-top: 1rem;">
                Your appointment is confirmed, though the confirmation notification could not be sent right now.
            </p>
        </c:if>

        <div class="actions-row">
            <a class="btn btn-primary" href="${pageContext.request.contextPath}/my-appointments">View My Appointments</a>
            <a class="btn btn-secondary" href="${pageContext.request.contextPath}/doctors">Back to Doctors</a>
        </div>
    </div>
</main>
</body>
</html>
