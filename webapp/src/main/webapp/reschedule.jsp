<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:if test="${requestScope.appointment == null || requestScope.doctor == null}">
    <c:redirect url="/my-appointments" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reschedule Appointment - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="container">
    <div class="card doctor-banner">
        <div>
            <span class="badge"><c:out value="${doctor.specialty}" /></span>
            <h1 style="margin-top: 0.45rem;">Reschedule Appointment #<c:out value="${appointment.appointmentId}" /></h1>
            <p class="subtitle" style="margin-bottom: 0;">
                <strong><c:out value="${doctor.name}" /></strong> &middot; Room <strong><c:out value="${doctor.room}" /></strong>
                <c:if test="${currentSlot != null}">
                    &middot; Current slot: <strong><c:out value="${currentSlot.slotDate}" /></strong> at <strong><c:out value="${currentSlot.startTime}" /></strong>
                </c:if>
            </p>
        </div>
        <a class="btn btn-secondary" href="${pageContext.request.contextPath}/my-appointments">&larr; Back to My Appointments</a>
    </div>

    <p class="subtitle">
        Pick a new available slot with <c:out value="${doctor.name}" />. Your invoice and total price stay the same.
    </p>

    <c:choose>
        <c:when test="${empty slotsByDate}">
            <div class="empty-state">
                No other available slots are currently open for <c:out value="${doctor.name}" />.
            </div>
        </c:when>
        <c:otherwise>
            <c:forEach var="entry" items="${slotsByDate}">
                <section class="date-group">
                    <h2 class="date-heading"><c:out value="${entry.key}" /></h2>
                    <div class="slot-list">
                        <c:forEach var="slot" items="${entry.value}">
                            <form class="inline-form" method="post"
                                  action="${pageContext.request.contextPath}/reschedule"
                                  onsubmit="return confirm('Move appointment #${appointment.appointmentId} to ${slot.slotDate} at ${slot.startTime}?');">
                                <input type="hidden" name="appointment_id" value="${appointment.appointmentId}">
                                <input type="hidden" name="new_slot_id" value="${slot.slotId}">
                                <button type="submit" class="slot-pill">
                                    <span><c:out value="${slot.startTime}" /></span>
                                    <span class="slot-status">Move here &rarr;</span>
                                </button>
                            </form>
                        </c:forEach>
                    </div>
                </section>
            </c:forEach>
        </c:otherwise>
    </c:choose>
</main>
</body>
</html>
