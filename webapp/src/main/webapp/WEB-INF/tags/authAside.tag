<%@ tag description="Split-screen clinic info aside panel for auth pages" pageEncoding="UTF-8" %>
<%@ attribute name="headline" required="true" type="java.lang.String" %>
<%@ attribute name="subtitle" required="true" type="java.lang.String" %>
<%@ attribute name="footerNote" required="true" type="java.lang.String" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>

<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />

<aside class="auth-aside">
  <div>
    <div class="auth-aside-brand">
      <span class="brand-mark" aria-hidden="true">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
          <path d="M12 5v14M5 12h14"/>
        </svg>
      </span>
      <span><c:out value="${clinicLabel}" /></span>
    </div>

    <h1 class="auth-aside-title" style="margin-top: 2rem;"><c:out value="${headline}" /></h1>
    <p class="auth-aside-copy"><c:out value="${subtitle}" /></p>

    <ol class="auth-steps">
      <jsp:doBody />
    </ol>
  </div>

  <div class="auth-aside-footer">
    <c:out value="${clinicLabel}" /> &middot; <c:out value="${footerNote}" />
  </div>
</aside>
