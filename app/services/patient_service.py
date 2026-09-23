"""
Service responsible for Patient management and identity resolution.
"""
from app.models import db, Patient

class PatientService:
    @staticmethod
    def get_or_create_patient(name, dob, contact_info):
        """
        Ensures a Patient record exists for the provided identity.

        This method attempts to locate a unique patient record using the 
        provided name and Date of Birth (DOB). If a matching record is 
        found, its ID is returned. Otherwise, a new record is initialized 
        and persisted to the database.

        :param name: Patient full name.
        :param dob: Patient date of birth (date object).
        :param contact_info: Patient contact details (must be encrypted if PHI).
        :return: Integer ID of the patient record.
        """
        patient = Patient.query.filter_by(name=name, dob=dob).first()
        if not patient:
            patient = Patient(name=name, dob=dob, contact_info=contact_info)
            db.session.add(patient)
            db.session.flush()
        return patient.id
