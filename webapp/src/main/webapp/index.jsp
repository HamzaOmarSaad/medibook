<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>

<c:if test="${empty requestScope.doctorsLoaded}">
  <jsp:forward page="/doctors" />
</c:if>

<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />
<c:set var="doctorCount" value="${not empty requestScope.doctors ? fn:length(requestScope.doctors) : 0}" />
<c:url var="cssUrl" value="/assets/styles.css" />
<c:url var="allDoctorsUrl" value="/doctors" />

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Doctors | <c:out value="${clinicLabel}" /></title>
  <t:headFonts />
  <link rel="stylesheet" href="<c:out value='${cssUrl}' />">
</head>
<body>
  <t:navbar activeNav="doctors" />

  <main class="page-shell">
    <div class="page-header">
      <div>
        <p class="page-eyebrow"><c:out value="${clinicLabel}" /> &middot; Specialist Directory</p>
        <h1 class="page-title">Clinic Doctors</h1>
        <p class="page-subtitle">Choose a specialist to check open appointment slots and consultation fees.</p>
      </div>
      <span class="badge badge-slate tabular">
        <c:out value="${doctorCount}" />
        <c:choose>
          <c:when test="${doctorCount == 1}">specialist</c:when>
          <c:otherwise>specialists</c:otherwise>
        </c:choose>
        <c:if test="${not empty requestScope.selectedSpecialty}">
          &middot; <c:out value="${requestScope.selectedSpecialty}" />
        </c:if>
      </span>
    </div>

    <section class="filter-bar" aria-label="Filter doctors by specialty">
      <div class="pill-group">
        <span class="filter-label">Specialty:</span>
        <a class="filter-pill <c:if test='${empty requestScope.selectedSpecialty}'>active</c:if>"
           href="<c:out value='${allDoctorsUrl}' />">All Specialties</a>

        <c:forEach var="spec" items="${requestScope.specialties}">
          <c:url var="specUrl" value="/doctors">
            <c:param name="specialty" value="${spec}" />
          </c:url>
          <a class="filter-pill <c:if test='${fn:toLowerCase(spec) eq fn:toLowerCase(requestScope.selectedSpecialty)}'>active</c:if>"
             href="<c:out value='${specUrl}' />">
            <c:out value="${spec}" />
          </a>
        </c:forEach>
      </div>

      <c:if test="${not empty requestScope.selectedSpecialty}">
        <a class="btn btn-ghost btn-sm" href="<c:out value='${allDoctorsUrl}' />">Reset filter</a>
      </c:if>
    </section>

    <c:choose>
      <c:when test="${empty requestScope.doctors}">
        <div class="empty-card">
          <h2>No doctors found</h2>
          <p class="page-subtitle">No specialists matched the selected filter.</p>
          <div style="margin-top: 1.25rem;">
            <a class="btn btn-primary" href="<c:out value='${allDoctorsUrl}' />">Show all doctors</a>
          </div>
        </div>
      </c:when>
      <c:otherwise>
        <section class="doctor-grid" aria-label="Doctors list">
          <c:forEach var="doc" items="${requestScope.doctors}" varStatus="loop">
            <c:url var="doctorSlotsUrl" value="/slots">
              <c:param name="doctor_id" value="${doc.doctorId}" />
            </c:url>
            <div class="doctor-card-wrap">
              <article class="doctor-card" style="animation-delay: <c:out value='${loop.index * 35}' />ms;">
                <div class="doctor-card-top">
                  <span class="badge badge-teal"><c:out value="${doc.specialty}" /></span>
                  <c:if test="${not empty doc.room}">
                    <span class="badge badge-slate tabular">Room <c:out value="${doc.room}" /></span>
                  </c:if>
                </div>

                <div class="doctor-identity">
                  <span class="doctor-monogram" aria-hidden="true">
                    <c:out value="${fn:toUpperCase(fn:substring(doc.specialty, 0, 2))}" />
                  </span>
                  <h2 class="doctor-name"><c:out value="${doc.name}" /></h2>
                </div>

                <div class="doctor-meta">
                  <span class="meta-label">Consultation fee</span>
                  <span class="fee-value tabular"><c:out value="${doc.formattedFee}" /></span>
                </div>

                <a class="btn btn-primary btn-block" href="<c:out value='${doctorSlotsUrl}' />">
                  View available slots &rarr;
                </a>
              </article>
            </div>
          </c:forEach>
        </section>
      </c:otherwise>
    </c:choose>
  </main>
</body>
</html>
