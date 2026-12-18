<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Doctor dashboard | MediBook</title>
  <t:headFonts />
  <link rel="stylesheet" href="${pageContext.request.contextPath}/assets/styles.css">
</head>
<body>
  <t:navbar activeNav="doctor" />
  <main class="page-shell bookings-shell">
    <header class="bookings-heading">
      <p class="page-eyebrow">Clinic schedule</p>
      <h1 class="page-title">Doctor dashboard</h1>
      <p class="page-subtitle">Choose a doctor and date to review the day’s appointments.</p>
    </header>

    <form class="dashboard-filter" method="get" action="${pageContext.request.contextPath}/doctor-dashboard">
      <div class="dashboard-filter-field">
        <label for="doctor-id">Doctor</label>
        <select class="input" id="doctor-id" name="doctor_id" required <c:if test="${empty doctors}">disabled</c:if>>
          <c:choose>
            <c:when test="${empty doctors}">
              <option value="">No doctors available</option>
            </c:when>
            <c:otherwise>
              <c:forEach var="doctor" items="${doctors}">
                <option value="<c:out value='${doctor.doctorId}' />" <c:if test="${doctor.doctorId eq doctorId}">selected</c:if>>
                  <c:out value="${doctor.name}" /> · <c:out value="${doctor.specialty}" />
                </option>
              </c:forEach>
            </c:otherwise>
          </c:choose>
        </select>
      </div>
      <div class="dashboard-filter-field">
        <label for="visit-date">Appointment date <span class="field-hint">(optional)</span></label>
        <input class="input" id="visit-date" type="date" name="date" value="<c:out value='${visitDate}' />" aria-describedby="visit-date-hint">
        <span class="field-hint" id="visit-date-hint">Leave blank to see all upcoming appointments.</span>
      </div>
      <button class="btn btn-primary dashboard-filter-submit" type="submit" <c:if test="${empty doctors}">disabled</c:if>>View appointments</button>
    </form>

    <c:if test="${param.completed eq '1'}">
      <p class="alert alert-success" role="status">The appointment was marked as completed.</p>
    </c:if>

    <c:choose>
      <c:when test="${empty doctors}">
        <section class="empty-card bookings-empty" aria-labelledby="no-doctors-title">
          <h2 id="no-doctors-title">No doctors are available</h2>
          <p class="page-subtitle">The doctor list is empty. Please try again later.</p>
        </section>
      </c:when>
      <c:when test="${empty visits}">
        <section class="empty-card bookings-empty" aria-labelledby="no-visits-title">
          <c:choose>
            <c:when test="${empty visitDate}">
              <h2 id="no-visits-title">No upcoming appointments</h2>
              <p class="page-subtitle">There are no confirmed future visits for <c:out value="${selectedDoctorName}" />.</p>
            </c:when>
            <c:otherwise>
              <h2 id="no-visits-title">No appointments for this date</h2>
              <p class="page-subtitle">There are no visits for <c:out value="${selectedDoctorName}" /> on <c:out value="${visitDate}" />. Choose another date to review the schedule.</p>
            </c:otherwise>
          </c:choose>
        </section>
      </c:when>
      <c:otherwise>
        <div class="booking-summary" aria-live="polite">
          <span class="booking-summary-count"><c:out value="${fn:length(visits)}" /></span>
          <span>
            <c:choose>
              <c:when test="${empty visitDate}">upcoming appointments for <c:out value="${selectedDoctorName}" /></c:when>
              <c:otherwise>appointments for <c:out value="${selectedDoctorName}" /> on <c:out value="${visitDate}" /></c:otherwise>
            </c:choose>
          </span>
        </div>
        <section class="booking-list" aria-label="Appointments for selected doctor and date">
          <c:forEach var="visit" items="${visits}">
            <article class="booking-list-card" aria-labelledby="visit-${visit.appointmentId}-patient">
              <div class="booking-list-head">
                <div>
                  <p class="booking-list-id">Appointment #<c:out value="${visit.appointmentId}" /></p>
                  <h2 id="visit-${visit.appointmentId}-patient"><c:out value="${visit.patientName}" /></h2>
                </div>
                <c:choose>
                  <c:when test="${visit.status eq 'CONFIRMED'}"><span class="badge badge-green">CONFIRMED</span></c:when>
                  <c:when test="${visit.status eq 'COMPLETED'}"><span class="badge badge-teal">COMPLETED</span></c:when>
                  <c:when test="${visit.status eq 'CANCELLED'}"><span class="badge badge-red">CANCELLED</span></c:when>
                  <c:otherwise><span class="badge badge-slate"><c:out value="${visit.status}" /></span></c:otherwise>
                </c:choose>
              </div>

              <dl class="booking-list-details">
                <div><dt>Date</dt><dd><c:out value="${visit.date}" /></dd></div>
                <div><dt>Time</dt><dd><c:out value="${visit.time}" /></dd></div>
                <div><dt>Reason for visit</dt><dd class="visit-reason-value"><c:out value="${visit.reason}" /></dd></div>
              </dl>

              <c:if test="${visit.status eq 'CONFIRMED'}">
                <form class="booking-card-action" method="post" action="${pageContext.request.contextPath}/doctor-dashboard">
                  <input type="hidden" name="appointment_id" value="<c:out value='${visit.appointmentId}' />">
                  <input type="hidden" name="doctor_id" value="<c:out value='${doctorId}' />">
                  <input type="hidden" name="date" value="<c:out value='${visitDate}' />">
                  <button class="btn btn-primary btn-sm" type="submit">Mark completed</button>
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
