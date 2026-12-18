<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>
<c:url var="cssUrl" value="/assets/styles.css">
  <c:param name="v" value="phase3-appointment-cards-3" />
</c:url>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>My appointments | MediBook</title>
  <t:headFonts />
  <link rel="stylesheet" href="<c:out value='${cssUrl}' />">
</head>
<body>
  <t:navbar activeNav="bookings" />
  <main class="page-shell bookings-shell">
    <header class="bookings-heading">
      <p class="page-eyebrow">Your care, in one place</p>
      <h1 class="page-title">My appointments</h1>
      <p class="page-subtitle">Review the appointments linked to your patient account.</p>
    </header>

    <c:if test="${param.cancelled eq '1'}">
      <p class="alert alert-success" role="status">Your appointment was cancelled successfully.</p>
    </c:if>

    <c:choose>
      <c:when test="${empty appointments}">
        <section class="empty-card bookings-empty" aria-labelledby="empty-appointments-title">
          <div class="booking-empty-mark" aria-hidden="true">＋</div>
          <h2 id="empty-appointments-title">No appointments yet</h2>
          <p class="page-subtitle">Your appointments will appear here after you book a visit.</p>
          <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Find a doctor</a>
        </section>
      </c:when>
      <c:otherwise>
        <p class="bookings-count"><c:out value="${fn:length(appointments)}" />
          <c:choose><c:when test="${fn:length(appointments) eq 1}">appointment</c:when><c:otherwise>appointments</c:otherwise></c:choose>
        </p>
        <section class="booking-list" aria-label="Your appointments">
          <c:forEach var="item" items="${appointments}">
            <article class="booking-list-card" aria-labelledby="appointment-${item.appointmentId}-doctor">
              <div class="booking-list-head">
                <div>
                  <p class="booking-list-id">Appointment #<c:out value="${item.appointmentId}" /></p>
                  <h2 id="appointment-${item.appointmentId}-doctor"><c:out value="${item.doctorName}" /></h2>
                  <c:if test="${not empty item.specialty}">
                    <p class="booking-list-specialty"><c:out value="${item.specialty}" /></p>
                  </c:if>
                </div>
                <c:choose>
                  <c:when test="${item.status eq 'CONFIRMED'}"><span class="badge badge-green">CONFIRMED</span></c:when>
                  <c:when test="${item.status eq 'CANCELLED'}"><span class="badge badge-red">CANCELLED</span></c:when>
                  <c:when test="${item.status eq 'COMPLETED'}"><span class="badge badge-teal">COMPLETED</span></c:when>
                  <c:otherwise><span class="badge badge-slate"><c:out value="${item.status}" /></span></c:otherwise>
                </c:choose>
              </div>

              <dl class="booking-list-details">
                <div><dt>Date</dt><dd><c:out value="${item.date}" /></dd></div>
                <div><dt>Time</dt><dd><c:out value="${item.time}" /></dd></div>
                <c:if test="${not empty item.room}"><div><dt>Room</dt><dd><c:out value="${item.room}" /></dd></div></c:if>
              </dl>
              <div class="booking-list-reason">
                <span>Reason for visit</span>
                <p><c:out value="${item.reason}" /></p>
              </div>
              <c:if test="${not empty item.bookedOn}">
                <p class="booking-list-created">Booked on <c:out value="${item.bookedOn}" /></p>
              </c:if>

              <c:if test="${item.status eq 'CONFIRMED'}">
                <form class="booking-card-action" method="post" action="${pageContext.request.contextPath}/my-appointments">
                  <input type="hidden" name="appointment_id" value="<c:out value='${item.appointmentId}' />">
                  <button class="btn btn-ghost btn-sm" type="submit">Cancel appointment</button>
                </form>
              </c:if>
            </article>
          </c:forEach>
        </section>
      </c:otherwise>
    </c:choose>
  </main>
</body>
</html>
