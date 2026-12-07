<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:if test="${requestScope.quote == null || requestScope.doctor == null || requestScope.slot == null}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confirm Booking - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="container">
    <h1>Review &amp; Confirm Booking</h1>
    <p class="subtitle">Review your appointment details and price breakdown before confirming.</p>

    <div class="booking-layout">
        <section class="card">
            <h2>Appointment Summary</h2>
            <ul class="detail-list">
                <li class="detail-row">
                    <span class="detail-label">Doctor</span>
                    <span class="detail-value"><c:out value="${doctor.name}" /></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Specialty</span>
                    <span class="detail-value"><span class="badge"><c:out value="${doctor.specialty}" /></span></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Room</span>
                    <span class="detail-value"><c:out value="${doctor.room}" /></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Date</span>
                    <span class="detail-value"><c:out value="${slot.slotDate}" /></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Time</span>
                    <span class="detail-value"><c:out value="${slot.startTime}" /></span>
                </li>
            </ul>
        </section>

        <section class="card">
            <h2>Price Breakdown</h2>
            <ul class="detail-list">
                <li class="detail-row">
                    <span class="detail-label">Consultation Fee</span>
                    <span class="detail-value"><c:out value="${quote.formattedConsultationFee}" /></span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Loyalty Discount</span>
                    <span class="detail-value <c:if test='${quote.loyaltyDiscount > 0}'>discount-value</c:if>">
                        <c:if test="${quote.loyaltyDiscount > 0}">-</c:if><c:out value="${quote.formattedLoyaltyDiscount}" />
                    </span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">
                        Insurance Coverage
                        <c:choose>
                            <c:when test="${not empty quote.insurancePlan}">
                                (<c:out value="${quote.insurancePlan}" />)
                            </c:when>
                            <c:otherwise>(None)</c:otherwise>
                        </c:choose>
                    </span>
                    <span class="detail-value <c:if test='${quote.insuranceCovered > 0}'>discount-value</c:if>">
                        <c:if test="${quote.insuranceCovered > 0}">-</c:if><c:out value="${quote.formattedInsuranceCovered}" />
                    </span>
                </li>
                <li class="detail-row">
                    <span class="detail-label">Booking Fee</span>
                    <span class="detail-value"><c:out value="${quote.formattedBookingFee}" /></span>
                </li>
                <li class="detail-row total-row">
                    <span class="detail-label">Total to Pay</span>
                    <span class="detail-value"><c:out value="${quote.formattedTotal}" /></span>
                </li>
            </ul>
        </section>
    </div>

    <section class="card">
        <h2>Visit Details</h2>
        <form method="post" action="${pageContext.request.contextPath}/book">
            <input type="hidden" name="doctor_id" value="${doctor.doctorId}">
            <input type="hidden" name="slot_id" value="${slot.slotId}">

            <div class="form-group">
                <label for="reason">Reason for Visit</label>
                <textarea id="reason" name="reason" rows="3" maxlength="255" required
                          placeholder="Briefly describe the reason for your appointment (e.g. Routine checkup, follow-up)..."></textarea>
                <div class="hint">Up to 255 characters.</div>
            </div>

            <div class="actions-row">
                <button type="submit" class="btn btn-primary">Confirm Booking</button>
                <a class="btn btn-secondary"
                   href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctorId}">
                    &larr; Change Slot
                </a>
            </div>
        </form>
    </section>
</main>
</body>
</html>
