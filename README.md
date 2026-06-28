# Expiry Tracker: Cloud-Native Automated Monitoring System

A Python-based cloud application designed to track household inventory and expiry dates. This project leverages AWS services to provide real-time tracking, automated reporting, and secure data storage.

## Key Features
* **Automated Expiry Alerts:** Real-time email notifications via AWS SES when items are near expiration.
* **Cloud-Native Database:** Utilizes Amazon DynamoDB for scalable, NoSQL data storage.
* **Streamlit UI:** A clean, responsive dashboard for managing inventory and viewing status reports.
* **DevSecOps Pipeline:** Automated CI/CD with integrated security and quality gates.

##  Technology Stack
* **Frontend:** Streamlit
* **Backend:** Python 3.9 (Boto3)
* **Cloud Infrastructure:** Amazon EC2 (Hosting), Amazon DynamoDB (Database), Amazon SES (Messaging)
* **DevOps:** GitHub Actions, Bandit (Security SAST), Pylint (Code Quality)

## CI/CD & Security Gates
This project follows a strict DevSecOps lifecycle. Every push to the `main` branch triggers a multi-stage pipeline:
1. **Security Scan:** Powered by `Bandit` to ensure no vulnerabilities or hardcoded secrets.
2. **Code Quality:** Powered by `Pylint` (Current Rating: **9.88/10**) to ensure PEP8 compliance.
3. **Automated Deployment:** Secure deployment to EC2 only after all quality/security gates pass.

## Installation & Setup
1. Clone the repository: `git clone <your-repo-link>`
2. Install dependencies: `pip install -r requirements.txt`
3. Configure your AWS credentials in a `.env` file (ensure it is ignored by git).
4. Run locally: `streamlit run app.py`


---
*Developed as part of the MSc in Cloud Computing at National College of Ireland.*
