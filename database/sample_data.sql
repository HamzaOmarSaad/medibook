USE clinic_system;
INSERT INTO doctors (name,specialty,consultation_fee,room) VALUES ('Dr. Mona Khaled','Cardiology',600,'A-101'),('Dr. Hany Fawzy','ENT',350,'A-102'),('Dr. Salma Adel','Dermatology',400,'B-201'),('Dr. Omar Nabil','Pediatrics',300,'B-202'),('Dr. Laila Samir','Dentistry',250,'C-301');
INSERT INTO slots (doctor_id,slot_date,start_time) SELECT d.doctor_id, s.slot_date, s.start_time FROM doctors d CROSS JOIN (SELECT DATE '2026-12-27' slot_date, TIME '10:00:00' start_time UNION ALL SELECT DATE '2026-12-27',TIME '10:30:00' UNION ALL SELECT DATE '2026-12-28',TIME '11:00:00' UNION ALL SELECT DATE '2026-12-28',TIME '11:30:00') s;
INSERT INTO insurance_plans (plan_code,plan_name,coverage_percent,max_coverage) VALUES ('BASIC','Basic',50,200),('GOLD','Gold',80,500),('STAFF','Staff',100,300);
-- No patients are inserted here; they must be created through POST /api/patients/register so passwords are hashed.
-- CREATE USER 'clinic_user'@'localhost' IDENTIFIED BY 'change_me';
-- GRANT SELECT, INSERT, UPDATE ON clinic_system.* TO 'clinic_user'@'localhost';
