                                        ### ZAHANATI DIGITAL
                                        Digital Healthcare Ecosystem

Project: Zahanati Digital  
Platform: Mobile Application, Web Dashboard & Backend API  
Architecture: Modular Monolith  
Primary Market: Tanzania  
Development Status: Initial Development



            1. PROJECT OVERVIEW/SCOPE
         
Zahanati Digital is an integrated digital healthcare platform designed to improve access to healthcare services
by connecting patients, pharmacies, doctors, healthcare providers and healthcare facilities through one unified ecosystem.
The platform provides digital access to medicines, pharmacy services, medical consultations, home-based healthcare services,
menstrual health tracking and healthcare education.
The system will be developed as a multi-platform ecosystem consisting of:
          1. Mobile Application for customers and patients.
          2. Web Dashboard for pharmacies, doctors, healthcare providers and administrators.
          3. Centralized Backend API.
          4. Centralized Database Infrastructure.
All applications will communicate through a shared backend API.

              2. PROJECT OBJECTIVES
The main objectives are:
- Improve access to medicines and pharmacy services.
- Connect patients with verified pharmacies.
- Enable patients to request and track medicine orders.
- Connect patients with qualified healthcare professionals.
- Provide access to basic healthcare services at home.
- Enable women to monitor their menstrual health.
- Provide accessible first aid and healthcare education.
- Digitize healthcare service coordination.
- Establish a scalable healthcare technology ecosystem.


        3. TECHNOLOGY STACK

| Component |            | Technology |

 Mobile Application ----------> Flutter & Dart 
 Backend ---------------------> Python & FastAPI 
 Database --------------------> PostgreSQL 
 Web Dashboard ---------------> React & TypeScript 
 Cache and Background Tasks --> Redis 
 API Communication -----------> RESTAPI / JSON 
 Authentication --------------> Phone Number + OTP 
 API Documentation -----------> OpenAPI / Swagger 
 Version Control -------------> Git & GitHub |
 Mobile Testing --------------> Android Emulator / Physical Devices 

        4. SYSTEM ARCHITECTURE
The system will initially follow a Modular Monolith Architecture.
A single backend application will contain independent business modules organized by domain.

                  ZAHANATI DIGITAL
                         |
          +--------------+--------------+
          |              |              |
      MOBILE APP     WEB DASHBOARD   ADMIN PANEL
       Flutter         React         React
          |              |              |
          +--------------+--------------+
                         |
                    REST API
                    FastAPI
                         |
          +--------------+--------------+
          |              |              |
      AUTH MODULE    BUSINESS MODULES   SECURITY
          |              |              |
          +--------------+--------------+
                         |
                    PostgreSQL
                         |
                       Redis

The architecture should support future expansion without requiring a complete system redesign.

       5. BACKEND DEVELOPER RESPONSIBILITIES
The Backend Developer will be responsible for:
      1. Backend architecture and implementation.
      2. PostgreSQL database design and management.
      3. REST API development using FastAPI.
      4. Authentication and authorization.
      5. User and role management.
      6. Pharmacy and medicine management.
      7. Inventory management.
      8. Order processing.
      9. Payment gateway integration.
      10. Doctor and consultation management.
      11. Home Care service management.
      12. HEDHI menstrual health management.
      13. First Aid content management.
      14. Administrative APIs.
      15. Notifications and background tasks.
      16. Data security and privacy.
      17. API documentation.
      18. Automated testing.
      19. Database migrations and backups.


        6. CORE SYSTEM MODULES
  6.1 Authentication and User Management
The authentication module manages user registration, login, identity verification and access permissions.
   Features
- Phone number registration.
- OTP verification.
- Customer profile creation.
- Login and logout.
- Session management.
- Password or PIN support where applicable.
- Role-based access control.
- Account management.

OTP Business Rules
  - OTP length: 6 digits.
  - OTP validity: 5 minutes.
  - OTP can only be used once.
  - Resend OTP after 60 seconds.
  - Maximum verification attempts: 5.
  - Lockout period: 10 minutes after maximum failed attempts.
  - First-time customers must complete their full name and profile.
OTP delivery must use an approved SMS provider. OTPs must not be stored as plaintext.


  6.2 Customer Management
  Features
    - Customer registration.
    - Personal profile management.
    - Phone number management.
    - Saved addresses.
    - Order history.
    - Consultation history.
    - Home Care booking history.
    - Notification preferences.
    - Privacy and consent management.

   6.3 Pharmacy Management
The pharmacy module enables pharmacies to register and operate within the platform.
  Features:
    - Pharmacy registration.
    - Pharmacy verification and approval.
    - Pharmacy profile management.
    - Pharmacy location.
    - Operating hours.
    - Pharmacy staff accounts.
    - Medicine catalogue.
    - Inventory management.
    - Stock updates.
    - Order management.
    - Prescription review.
    - Refund management.
    - Sales and transaction history.
Pharmacy accounts must be verified and approved before accessing operational services.

  6.4 Medicine Management
Features:
      - Medicine catalogue.
      - Medicine categories.
      - Medicine search.
      - Medicine descriptions.
      - Medicine pricing.
      - Medicine availability.
      - Pharmacy-specific stock.
      - Prescription requirements.
      - Medicine details and images.

  Search Rules:
        - Minimum search length: 2 characters.
        - Search should support medicine name and relevant categories.
        - Results should indicate pharmacy availability.
Prescription-only medicines must follow applicable Tanzanian laws and professional requirements.

    6.5 Orders and Prescription Management
  Features:
        - Shopping cart.
        - Medicine ordering.
        - Multiple medicine items.
        - Prescription upload.
        - Prescription review.
        - Order confirmation.
        - Order status tracking.
        - Order cancellation.
        - Refund processing.
        - Order history.

  Business Rules:
          - Minimum order quantity: 1 item.
          - Maximum order quantity: 20 items.
          - Prescription formats: PDF, JPG and PNG.
          - Maximum prescription file size: 5 MB.
          - Unpaid orders expire after 24 hours.
          - Stock should be reserved during payment processing.
          - Order status changes must be recorded.

    6.6 Payment Management
The payment module handles transactions between customers and service providers.
    Features:
        - Mobile money integration.
        - Payment initiation.
        - Payment confirmation.
        - Transaction reference management.
        - Payment status tracking.
        - Payment reconciliation.
        - Refund processing.
        - Transaction history.
The system should support integration with an approved payment aggregator.
Payment processing must use secure callbacks or webhooks, transaction verification and idempotency controls.

    6.7 Doctor Management
   Features:
        - Doctor registration.
        - Professional profile.
        - Medical specialization.
        - Licence information.
        - Licence verification.
        - Account approval.
        - Availability management.
        - Consultation management.
Doctors must be verified before providing services through the platform.

     6.8 Medical Consultation and Chat
    Features:
        - Patient-doctor communication.
        - Text-based consultation.
        - Consultation requests.
        - Doctor availability.
        - Consultation status.
        - Conversation history.
        - Consultation records.
        - Notifications.
Medical advice and prescribing workflows must comply with applicable professional and legal requirements.

      6.9 Home Care Module
The Home Care module connects patients with qualified healthcare providers who offer approved basic healthcare 
services at patients homes.
Operating Model: Healthcare Provider Network.
Service Coverage: Home-based services and coordinated healthcare services.

  Core Features
        - Home Care service catalogue.
        - Healthcare provider registration.
        - Provider verification.
        - Provider profiles.
        - Service categories.
        - Patient service requests.
        - Patient location management.
        - Service area management.
        - Provider availability.
        - Booking and scheduling.
        - Provider assignment.
        - Booking acceptance or rejection.
        - Service status tracking.
        - Service pricing.
        - Payment processing.
        - Service completion records.
        - Patient feedback and ratings.
        - Booking history.

   Proposed Service Categories
        - Blood pressure measurement.
        - Blood glucose measurement.
        - Temperature measurement.
        - Basic nursing services.
        - Elderly care support.
        - Basic post-hospital care.
        - Other approved home healthcare services.

     Home Care Workflow
          1. Customer opens Home Care.
          2. Customer selects a healthcare service.
          3. Customer provides location and preferred schedule.
          4. System identifies suitable available providers.
          5. Provider receives the service request.
          6. Provider accepts or rejects the request.
          7. Customer receives booking confirmation.
          8. Payment is processed according to the service payment rules.
          9. Provider delivers the service.
          10. Provider records service completion.
          11. Customer receives a service summary and can submit feedback.
The system must support service cancellation, provider unavailability and booking reassignment.

      6.10 HEDHI — Women's Menstrual Health Tracker
The HEDHI module is designed to help women record and monitor their menstrual health.

     Core Features
          - Menstrual period recording.
          - First day of menstruation.
          - Last day of menstruation.
          - Menstrual cycle length tracking.
          - Period duration tracking.
          - Estimated next period.
          - Estimated ovulation date.
          - Estimated fertile window.
          - Menstrual symptoms tracking.
          - Mood tracking.
          - Physical changes tracking.
          - Cycle history.
          - Monthly calendar.
          - Personal health insights.
          - Period reminders.
          - Menstrual health education.

    Menstrual Health Tracking
Users should be able to record:
          - Menstrual flow.
          - Cramps and pain.
          - Headaches.
          - Breast tenderness.
          - Fatigue.
          - Mood changes.
          - Other personal symptoms.

    HEDHI Privacy and Security
        - Menstrual health data must be treated as sensitive personal health information.
        - Apply strict access control.
        - Encrypt sensitive information where appropriate.
        - Protect personal cycle history.
        - Provide appropriate consent and privacy controls.
        - Do not expose menstrual data to pharmacies, doctors or other users without appropriate authorization and consent.

     Important Prediction Disclaimer
Cycle predictions, ovulation dates and fertile windows are estimates based on recorded cycle information. They must not be 
presented as medical diagnoses or guaranteed safe periods for contraception.

     6.11 First Aid Module
The First Aid module provides accessible healthcare education and basic emergency guidance.
   Features:
      - First aid educational content.
      - Health topics and categories.
      - Step-by-step instructions.
      - Images and illustrations.
      - Emergency guidance.
      - Searchable content.
      - Content management through the administration dashboard.
First Aid educational content must be reviewed and approved by qualified healthcare professionals.
First Aid information should be accessible without requiring customer login.

     6.12 Administration Module
The administration module provides centralized platform management.
    Features:
        - Admin authentication.
        - Customer management.
        - Pharmacy management.
        - Pharmacy verification.
        - Doctor management.
        - Doctor licence verification.
        - Healthcare provider management.
        - Home Care service management.
        - Medicine catalogue management.
        - Order monitoring.
        - Payment monitoring.
        - Refund management.
        - HEDHI content management.
        - First Aid content management.
        - Reports and analytics.
        - Platform configuration.
        - Audit logs.
        - User role and permission management.

      7. PROPOSED BACKEND PROJECT STRUCTURE
      
              backend/
              │
              ├── app/
              │   ├── main.py
              │   │
              │   ├── core/
              │   │   ├── config.py
              │   │   ├── database.py
              │   │   ├── security.py
              │   │   ├── permissions.py
              │   │   └── exceptions.py
              │   │
              │   ├── api/
              │   │   └── v1/
              │   │       └── router.py
              │   │
              │   ├── modules/
              │   │   ├── authentication/
              │   │   ├── customers/
              │   │   ├── pharmacies/
              │   │   ├── medicines/
              │   │   ├── inventory/
              │   │   ├── orders/
              │   │   ├── prescriptions/
              │   │   ├── payments/
              │   │   ├── doctors/
              │   │   ├── consultations/
              │   │   ├── home_care/
              │   │   ├── hedhi/
              │   │   ├── first_aid/
              │   │   ├── notifications/
              │   │   └── administration/
              │   │
              │   ├── common/
              │   └── tests/
              │
              ├── migrations/
              ├── scripts/
              ├── requirements.txt
              ├── .env.example
              ├── .gitignore
              └── README.md
Each module should have a clear separation of responsibilities, including models, schemas, services, repositories 
and API routes where appropriate.

        8. PROPOSED API STRUCTURE
All API endpoints must use versioning.
  Base path: "/api/v1/"

      | Module |                  | Proposed API Prefix |
      
       Authentication ------------>  "/auth/"
       Customers ----------------->  "/customers/" 
       Pharmacies ---------------->  "/pharmacies/"
       Medicines ----------------->  "/medicines/"
       Inventory ----------------->  "/inventory/"
       Orders -------------------->  "/orders/" 
       Prescriptions ------------->  "/prescriptions/" 
       Payments  ----------------->  "/payments/"
       Doctors  ------------------>  "/doctors/"
       Consultations ------------->  "/consultations/" 
       Home Care ----------------->  "/home-care/"
       HEDHI  -------------------->  "/hedhi/"
       First Aid ----------------->  "/first-aid/" 
       Notifications ------------->  "/notifications/" 
       Administration ------------>  "/admin/"
These are proposed API groups. Detailed endpoints, request schemas and response schemas must be agreed upon and
documented before frontend integration.

   9. DATABASE REQUIRMENTS
PostgreSQL will be the primary relational database.
 The Backend Developer must design and document:
        - Database tables and relationships.
        - Primary and foreign keys.
        - Database constraints.
        - Indexes.
        - Data validation.
        - Database migrations.
        - Transaction management.
        - Backup and recovery.
        - Audit logs.
        - Data retention.
        - Sensitive health information protection.
The database must support customers, pharmacies, medicines, inventory, orders, payments, doctors, consultations,
Home Care bookings, healthcare providers, HEDHI records, notifications and administration.

       10. SECURITY & PRIVACY REQUIREMENTS
Security and privacy must be considered throughout development.
Requirements include:
          - Secure authentication.
          - Role-based access control.
          - Secure token management.
          - Password and OTP protection.
          - HTTPS in production.
          - Request validation.
          - Rate limiting.
          - Secure file uploads.
          - Database access controls.
          - Sensitive data encryption where appropriate.
          - Audit logging.
          - Secure payment verification.
          - Protection against unauthorized access.
          - Backup and recovery procedures.
Healthcare and menstrual information must receive appropriate privacy protections under applicable Tanzanian laws and regulations.


       11. API DOCUMENTATION & TESTING
FastAPI automatic documentation should be enabled.
    Development documentation:
      - Swagger UI: `/docs`
      - ReDoc: `/redoc`

   The Backend Developer must provide:
      - API endpoint documentation.
      - Request and response examples.
      - HTTP status codes.
      - Authentication requirements.
      - Validation rules.
      - Error response formats.
      - Automated unit tests.
      - Integration tests.

     12. DEVELOPMENT STANDARD
All developers must follow these standards:
          1. Use Git and GitHub for source control.
          2. Use feature branches.
          3. Submit changes through Pull Requests.
          4. Keep modules independent and maintainable.
          5. Never commit credentials or `.env` files.
          6. Maintain API documentation.
          7. Write tests for critical features.
          8. Use database migrations.
          9. Follow consistent naming conventions.
          10. Coordinate API changes with frontend developers.

      13. TEAM RESPONSIBILITY

| Team Member |                                       | Main Responsibility |

 Mobile Developer ----------------------------->  Flutter mobile application, UI/UX, navigation and API integration 
 Backend Developer ---------------------------->  FastAPI, PostgreSQL, business logic, APIs, authentication and integrations 
 Web Developer -------------------------------->  React dashboards, pharmacy portal, doctor portal and administration interfaces 
All developers must work with shared technical documentation and agreed API contracts.

      14. MVP DEVELOPMENT SCOPE 
The initial release will include:
          1. Customer registration and authentication.
          2. Pharmacy registration and verification.
          3. Medicine catalogue and search.
          4. Pharmacy inventory management.
          5. Medicine ordering.
          6. Prescription upload and review.
          7. Mobile money payment integration.
          8. Doctor registration and verification.
          9. Text-based medical consultation.
          10. Home Care services and bookings.
          11. HEDHI menstrual health tracking.
          12. First Aid education.
          13. Administration dashboard.
          14. Notifications.
Features such as AI symptom checking, ambulance dispatch, video consultation, appointment booking and full electronic
health records are outside the initial MVP unless separately approved.

      15. DEVELOPMENT PHASES
 Phase 1 — Foundation
      - Development environment.
      - Repository setup.
      - Backend initialization.
      - Database configuration.
      - Authentication.

 Phase 2 — Core Healthcare Services
      - Customer management.
      - Pharmacy management.
      - Medicine catalogue.
      - Inventory.
      - Orders.
      - Prescriptions.
      - Payments.

 Phase 3 — Healthcare Services
      - Doctors.
      - Consultations.
      - Home Care.
      - Healthcare provider network.

 Phase 4 — Women's Health and Education
      - HEDHI Tracker.
      - Menstrual health records.
      - First Aid content.

 Phase 5 — Administration and Integration
      - Admin dashboard.
      - Reporting.
      - Notifications.
      - Mobile and web API integration.

 Phase 6 — Testing and Deployment
      - Security testing.
      - Functional testing.
      - Performance testing.
      - User acceptance testing.
      - Production deployment.

   16. BACKEND DEVELOPER DELIVERABLES
The Backend Developer is expected to deliver:
        1. Backend source code.
        2. Documented backend architecture.
        3. PostgreSQL database schema.
        4. Database migrations.
        5. Authentication system.
        6. Functional REST APIs.
        7. API documentation.
        8. Automated tests.
        9. Environment configuration documentation.
        10. Integration instructions for Flutter and React.
        11. Deployment documentation.
        12. Backup and security documentation.

17. Important Project Considerations
Zahanati Digital is a healthcare platform and must be developed with attention to patient safety, data privacy, 
professional licensing and applicable Tanzanian healthcare regulations.
Prescription workflows, medicine eligibility, medical consultations, Home Care services and clinical educational
content must be reviewed against relevant professional and regulatory requirements.
The system should be designed to scale as more pharmacies, healthcare providers, facilities and customers join the platform.


ZAHANATI DIGITAL
*Connecting People to Healthcare Through Technology.*
