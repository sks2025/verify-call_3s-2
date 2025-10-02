-- Insert dummy data for testing PDF generation

-- Insert a claim first
INSERT INTO claims (claim_number, patient_mobile, hospital_city, hospital_state, language, status)
VALUES ('CLM-2024-001', '+91-9876543210', 'Mumbai', 'MH', 'English', 'open');

-- Get the claim ID (assuming it's 1 for the first record)
-- Insert claim details
INSERT INTO claim_details (
    claim_number,
    patient_name,
    doj,
    patient_relationship,
    mobile_number,
    insured_name,
    product,
    hospital_name,
    hospital_location,
    age,
    diagnosis,
    date_of_admission,
    date_of_discharge,
    policy_type,
    employment_details,
    informer_name,
    informer_relation,
    patient_statement,
    current_status,
    claim_history,
    other_health_insurance,
    treating_doctor,
    advance_paid,
    room_type,
    icu_stay,
    tests_done,
    treatments_given,
    previous_treatment,
    past_hospitalizations,
    past_surgery,
    covid_vaccination,
    social_habits,
    patient_seen_on_call,
    iv_line_active,
    patient_joined_on_time,
    final_assessment,
    conclusion_type,
    case_received_date,
    vi_completed_date,
    investigating_doctor,
    match_score,
    geo_location,
    aadhar_url
) VALUES (
    'CLM-2024-001',
    'John Doe',
    '2020-01-15',
    'Self',
    '+91-9876543210',
    'Jane Doe',
    'Health Insurance Premium',
    'City Hospital',
    'Mumbai Central',
    35,
    'Acute Myocardial Infarction',
    '2024-01-10',
    '2024-01-20',
    'Individual',
    'Software Engineer at Tech Corp',
    'Mary Smith',
    'Sister',
    'Patient experienced severe chest pain and was admitted for emergency treatment.',
    'Discharged',
    'Previous claim for dental treatment in 2022',
    'None',
    'Dr. Rajesh Kumar',
    '₹50,000',
    'Private Room',
    '5 days',
    'ECG, Echo, Cardiac Enzymes, CT Scan',
    'Angioplasty, Medication',
    'Hypertension medication',
    'Appendectomy in 2015',
    'CABG in 2018',
    'Fully Vaccinated',
    'Non-smoker, occasional alcohol',
    'Yes',
    'Yes',
    'Yes',
    'Patient condition stable, treatment successful. All medical records verified.',
    'Approved',
    '2024-01-08',
    '2024-01-22',
    'Dr. Priya Sharma',
    '95%',
    '19.0760° N, 72.8777° E',
    'https://s3.amazonaws.com/verifycall-documents/aadhar_123456789.pdf'
);

-- Insert a meeting
INSERT INTO meetings (room_name, session_id, claim_id, patient_name, procedure, status)
VALUES ('room-CLM-2024-001', 'session-12345', 1, 'John Doe', 'Medical Verification', 'completed');

-- Insert a recording
INSERT INTO recordings (meeting_id, s3_key, s3_url, mime_type, duration_sec, latitude, longitude, geo_accuracy_m)
VALUES (1, 'recordings/CLM-2024-001/session-12345.mp4', 'https://s3.amazonaws.com/verifycall-recordings/CLM-2024-001/session-12345.mp4', 'video/mp4', 1800, 19.0760, 72.8777, 10.5);
