# Ethical Issues and Mitigation — OEMS

| ID | Ethical issue | Potential harm / affected party | Mitigation measure | Current status |
|---|---|---|---|---|
| E-01 | Student data privacy | Personal details and academic records may be viewed by unauthorized people. | Restrict access to authenticated users with role and ownership checks; collect only necessary information. | Role checks exist; privacy review still required. |
| E-02 | Password/account security | Compromised accounts could expose student or examiner data. | Hash passwords, use HTTPS in deployment, protect the session secret and define a suitable password policy. | Password hashing exists; HTTPS and production secret configuration are deployment requirements. |
| E-03 | Answer-key confidentiality | Students could access correct answers before submission, undermining fairness. | Keep correct options on the server and return only question text/options to the student view. | Student question query omits `correct_option`. |
| E-04 | Incorrect or unfair evaluation | An incorrect answer key or exam configuration could produce unfair results. | Have examiners review questions, correct options, duration and pass marks before conducting the exam; provide an error-reporting/correction process. | Review process is recommended; no approval workflow is evidenced. |
| E-05 | Cheating / academic integrity | Unauthorized assistance or answer sharing may undermine assessment. | Publish clear rules; consider proportionate invigilation only with institutional approval and privacy safeguards. | Automated proctoring is not implemented. |
| E-06 | Unequal digital access | Poor connectivity or limited devices may disadvantage some students. | Provide approved campus facilities or alternative arrangements; test on modest devices and connections. | Institutional/process mitigation recommended. |
| E-07 | Accessibility barriers | Students with disabilities may be unable to use controls or understand content. | Follow accessible design practices: semantic labels, keyboard navigation, contrast and screen-reader testing. | Requires accessibility audit and testing. |
| E-08 | Outage or lost submission | Technical failure during an exam may interrupt work or lose data. | Back up the database, test recovery, monitor service and define an incident/extra-time procedure. | Backup/recovery process not evidenced in supplied code. |
| E-09 | Misuse of result data | Results may be shared or used beyond their educational purpose. | Limit result access, define retention/deletion rules and explain how results are used. | Role/ownership checks exist; retention policy must be defined. |
| E-10 | Excessive or undisclosed monitoring | Intrusive monitoring may affect student dignity and privacy. | Do not introduce webcam, biometric or AI monitoring without necessity assessment, clear notice, appropriate consent/legal review, minimization and retention limits. | No such monitoring is implemented. |

## Ethical principles
- **Privacy:** collect and expose only necessary student information.
- **Fairness:** apply examination and evaluation rules consistently.
- **Transparency:** explain duration, pass criteria, result calculation and data use.
- **Accessibility:** support students with different needs.
- **Accountability:** define who may create exams, change answer keys, access results and respond to disputes.

Recommendations above are not claims that the corresponding features already exist in the current MVP.
