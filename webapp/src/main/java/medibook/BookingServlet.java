package medibook;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;

@WebServlet("/booking/*")
public class BookingServlet extends HttpServlet {
    private final ApiClient api = new ApiClient();

    public static final class QuoteView {
        private final double consultationFee, loyaltyDiscount, insuranceCovered, bookingFee, total;
        private final String insurancePlan;
        QuoteView(JsonObject j) {
            consultationFee=num(j,"consultation_fee"); loyaltyDiscount=num(j,"loyalty_discount");
            insuranceCovered=num(j,"insurance_covered"); bookingFee=num(j,"booking_fee"); total=num(j,"total");
            insurancePlan=str(j,"insurance_plan");
        }
        public double getConsultationFee(){return consultationFee;} public double getLoyaltyDiscount(){return loyaltyDiscount;}
        public double getInsuranceCovered(){return insuranceCovered;} public double getBookingFee(){return bookingFee;}
        public double getTotal(){return total;} public String getInsurancePlan(){return insurancePlan;}
        public String getFormattedConsultationFee(){return ServletSupport.formatMoney(consultationFee);}
        public String getFormattedLoyaltyDiscount(){return ServletSupport.formatMoney(loyaltyDiscount);}
        public String getFormattedInsuranceCovered(){return ServletSupport.formatMoney(insuranceCovered);}
        public String getFormattedBookingFee(){return ServletSupport.formatMoney(bookingFee);}
        public String getFormattedTotal(){return ServletSupport.formatMoney(total);}
    }
    public static final class InvoiceView {
        private final double insuranceCovered, bookingFee, total;
        InvoiceView(JsonObject j){insuranceCovered=num(j,"insurance_covered");bookingFee=num(j,"booking_fee");total=num(j,"total");}
        public double getInsuranceCovered(){return insuranceCovered;} public double getBookingFee(){return bookingFee;}
        public String getFormattedInsuranceCovered(){return ServletSupport.formatMoney(insuranceCovered);}
        public String getFormattedBookingFee(){return ServletSupport.formatMoney(bookingFee);}
        public double getTotal(){return total;} public String getFormattedTotal(){return ServletSupport.formatMoney(total);}
    }
    public static final class BookingView {
        private final int appointmentId; private final String status, notification;
        private final ServletSupport.DoctorView doctor; private final ServletSupport.SlotView slot; private final InvoiceView invoice;
        BookingView(JsonObject j){appointmentId=j.get("appointment_id").getAsInt();status=str(j,"status");notification=str(j,"notification");
            JsonObject d=j.getAsJsonObject("doctor"),s=j.getAsJsonObject("slot"),i=j.getAsJsonObject("invoice");
            doctor=new ServletSupport.DoctorView(d.get("doctor_id").getAsInt(),str(d,"name"),"",0,str(d,"room"));
            slot=new ServletSupport.SlotView(s.get("slot_id").getAsInt(),d.get("doctor_id").getAsInt(),str(s,"slot_date"),str(s,"start_time"),"");
            invoice=new InvoiceView(i);}
        public int getAppointmentId(){return appointmentId;} public String getStatus(){return status;} public String getNotification(){return notification;}
        public ServletSupport.DoctorView getDoctor(){return doctor;} public ServletSupport.SlotView getSlot(){return slot;} public InvoiceView getInvoice(){return invoice;}
    }

    @Override protected void doPost(HttpServletRequest req,HttpServletResponse res) throws ServletException,IOException {
        req.setCharacterEncoding("UTF-8"); String path=req.getPathInfo();
        if("/quote".equals(path)){showQuote(req,res);return;}
        if("/confirm".equals(path)){confirm(req,res);return;}
        ServletSupport.forwardError(req,res,404,"NOT_FOUND","Booking page was not found.","/doctors","Back to doctors");
    }

    private void showQuote(HttpServletRequest req,HttpServletResponse res) throws ServletException,IOException {
        Integer patientId=patientId(req); Integer doctorId=ServletSupport.parsePositiveInt(req.getParameter("doctor_id"));
        Integer slotId=ServletSupport.parsePositiveInt(req.getParameter("slot_id"));
        if(patientId==null||doctorId==null||slotId==null){validation(req,res,"Choose a valid doctor and time slot.");return;}
        ApiClient.Result dr=api.get(ConfigLoader.get("DOCTOR_BASE_URL")+"/api/doctors/"+doctorId);
        if(failed(req,res,dr,"/doctors","Back to doctors"))return;
        ApiClient.Result sr=api.get(ConfigLoader.get("DOCTOR_BASE_URL")+"/api/slots/"+slotId);
        if(failed(req,res,sr,"/slots?doctor_id="+doctorId,"Back to available times"))return;
        JsonObject slot=sr.body().getAsJsonObject();
        if(slot.get("doctor_id").getAsInt()!=doctorId){validation(req,res,"That time does not belong to the selected doctor.");return;}
        if(!"AVAILABLE".equals(str(slot,"status"))){ServletSupport.forwardError(req,res,409,"SLOT_NOT_AVAILABLE","This time was just taken. Choose another available slot.","/slots?doctor_id="+doctorId,"Choose another time");return;}
        JsonObject body=new JsonObject();body.addProperty("patient_id",patientId);body.addProperty("doctor_id",doctorId);
        ApiClient.Result qr=api.post(ConfigLoader.get("BILLING_BASE_URL")+"/api/billing/quote",body);
        if(failed(req,res,qr,"/slots?doctor_id="+doctorId,"Back to available times"))return;
        req.setAttribute("doctor",ServletSupport.parseDoctor(dr.body().getAsJsonObject())); req.setAttribute("slot",ServletSupport.parseSlot(slot));
        req.setAttribute("quote",new QuoteView(qr.body().getAsJsonObject())); req.getRequestDispatcher("/booking.jsp").forward(req,res);
    }

    private void confirm(HttpServletRequest req,HttpServletResponse res) throws ServletException,IOException {
        Integer patientId=patientId(req),doctorId=ServletSupport.parsePositiveInt(req.getParameter("doctor_id")),slotId=ServletSupport.parsePositiveInt(req.getParameter("slot_id"));
        if(patientId==null||doctorId==null||slotId==null){validation(req,res,"Review your appointment and try again.");return;}
        JsonObject body=new JsonObject();body.addProperty("patient_id",patientId);body.addProperty("doctor_id",doctorId);body.addProperty("slot_id",slotId);
        String reason=ServletSupport.trimToNull(req.getParameter("reason"));
        if(reason==null)body.add("reason",com.google.gson.JsonNull.INSTANCE);else body.addProperty("reason",reason);
        ApiClient.Result result=api.post(ConfigLoader.get("APPOINTMENT_BASE_URL")+"/api/appointments/book",body);
        if(failed(req,res,result,"/slots?doctor_id="+doctorId,"Back to available times"))return;
        if(result.status()!=201||result.body()==null||!result.body().isJsonObject()){
            ServletSupport.forwardError(req,res,502,"INVALID_RESPONSE","The appointment service returned an unexpected response.","/slots?doctor_id="+doctorId,"Back to available times");return;}
        try{req.setAttribute("booking",new BookingView(result.body().getAsJsonObject()));req.getRequestDispatcher("/confirmation.jsp").forward(req,res);}
        catch(RuntimeException ex){ServletSupport.forwardError(req,res,502,"INVALID_RESPONSE","The booking confirmation could not be displayed.","/doctors","Back to doctors");}
    }
    private static Integer patientId(HttpServletRequest req){Object id=req.getSession(false)==null?null:req.getSession(false).getAttribute("patient_id");return id instanceof Integer?(Integer)id:null;}
    private static boolean failed(HttpServletRequest req,HttpServletResponse res,ApiClient.Result r,String back,String label)throws ServletException,IOException{if(r.unavailable()||r.status()>=400){ServletSupport.forwardApiError(req,res,r,back,label);return true;}return false;}
    private static void validation(HttpServletRequest req,HttpServletResponse res,String message)throws ServletException,IOException{ServletSupport.forwardError(req,res,400,"VALIDATION_ERROR",message,"/doctors","Back to doctors");}
    private static double num(JsonObject j,String k){return j.has(k)&&!j.get(k).isJsonNull()?j.get(k).getAsDouble():0d;}
    private static String str(JsonObject j,String k){return j.has(k)&&!j.get(k).isJsonNull()?j.get(k).getAsString():"";}
}
