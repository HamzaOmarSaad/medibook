<%@ tag description="Shared MediBook top navigation bar" pageEncoding="UTF-8" %>
<%@ attribute name="activeNav" required="false" type="java.lang.String" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>

<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />
<c:url var="doctorsUrl" value="/doctors" />
<c:url var="bookingsUrl" value="/bookings" />
<c:url var="myAppointmentsUrl" value="/my-appointments" />
<c:url var="doctorDashboardUrl" value="/doctor-dashboard" />
<c:url var="logoutUrl" value="/logout" />
<c:url var="loginUrl" value="/login.jsp" />
<c:url var="registerUrl" value="/register.jsp" />
<c:set var="brandUrl" value="${not empty sessionScope.patient_id ? doctorsUrl : loginUrl}" />

<header class="topbar">
  <div class="topbar-inner">
    <a class="brand-lockup" href="<c:out value='${brandUrl}' />">
      <span class="brand-mark" aria-hidden="true">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
          <path d="M12 5v14M5 12h14"/>
        </svg>
      </span>
      <span>
        <c:out value="${clinicLabel}" />
        <span class="brand-sub">Clinic Appointment Portal</span>
      </span>
    </a>

    <nav class="nav-links" aria-label="Primary navigation">
      <c:choose>
        <c:when test="${not empty sessionScope.patient_id}">
          <a class="nav-link <c:if test='${activeNav eq "doctors"}'>active</c:if>" href="<c:out value='${doctorsUrl}' />">Doctors</a>
          <a class="nav-link <c:if test='${activeNav eq "doctor"}'>active</c:if>" href="<c:out value='${doctorDashboardUrl}' />">Doctor dashboard</a>
          <a class="nav-link <c:if test='${activeNav eq "bookings"}'>active</c:if>" href="<c:out value='${myAppointmentsUrl}' />">My appointments</a>
          <span class="user-chip">
            <span class="user-dot" aria-hidden="true"></span>
            <c:out value="${not empty sessionScope.patient_name ? sessionScope.patient_name : 'Patient'}" />
          </span>
          <a class="btn btn-ghost btn-sm" href="<c:out value='${logoutUrl}' />">Sign out</a>
        </c:when>
        <c:otherwise>
          <a class="btn btn-ghost btn-sm" href="<c:out value='${loginUrl}' />">Sign in</a>
          <a class="btn btn-primary btn-sm" href="<c:out value='${registerUrl}' />">Register</a>
        </c:otherwise>
      </c:choose>
    </nav>
  </div>
</header>
