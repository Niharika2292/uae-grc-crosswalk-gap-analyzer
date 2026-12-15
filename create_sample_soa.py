import pandas as pd

sample_data = [
    {
        "Control_ID": "A.5.1",
        "Control_Name": "Policies for information security",
        "Applicability": "Applicable",
        "Implementation_Status": "Implemented",
        "Justification": "Core ISMS requirement.",
        "Current_Control_Description": "Annual Information Security Policy approved by CTO; covers general IT security but has no UAE PDPL privacy section."
    },
    {
        "Control_ID": "A.5.14",
        "Control_Name": "Information transfer",
        "Applicability": "Applicable",
        "Implementation_Status": "Partial",
        "Justification": "Customer onboarding data moves between UAE and EU cloud hosting.",
        "Current_Control_Description": "TLS 1.3 enforced on all APIs; cross-border transfer impact assessment and standard contractual clauses not yet documented."
    },
    {
        "Control_ID": "A.5.19",
        "Control_Name": "Information security in supplier relationships",
        "Applicability": "Applicable",
        "Implementation_Status": "Implemented",
        "Justification": "Third-party KYC and cloud vendors used.",
        "Current_Control_Description": "Vendor security questionnaires completed during onboarding; standard MSAs lack UAE PDPL Art. 8 processor clauses."
    },
    {
        "Control_ID": "A.5.24",
        "Control_Name": "Information security incident management planning",
        "Applicability": "Applicable",
        "Implementation_Status": "Implemented",
        "Justification": "24/7 SOC operations.",
        "Current_Control_Description": "Technical IR playbook exists for malware and DDoS; does not define UAE Data Office breach notification timelines or templates."
    },
    {
        "Control_ID": "A.5.34",
        "Control_Name": "Privacy and protection of PII",
        "Applicability": "Not Applicable",
        "Implementation_Status": "Not Started",
        "Justification": "Assumed covered under general confidentiality agreements.",
        "Current_Control_Description": "No formal DSAR portal or workflow for customer access, correction, or erasure requests."
    },
    {
        "Control_ID": "A.8.10",
        "Control_Name": "Information deletion",
        "Applicability": "Applicable",
        "Implementation_Status": "Planned",
        "Justification": "Database archiving in backlog.",
        "Current_Control_Description": "Customer records are retained indefinitely in production S3 buckets without automated purge rules."
    },
    {
        "Control_ID": "A.8.15",
        "Control_Name": "Logging",
        "Applicability": "Applicable",
        "Implementation_Status": "Implemented",
        "Justification": "SIEM deployed.",
        "Current_Control_Description": "Centralized SIEM collects firewall and app logs for 90 days; NTP sync not verified across all microservices."
    },
    {
        "Control_ID": "A.8.24",
        "Control_Name": "Use of cryptography",
        "Applicability": "Applicable",
        "Implementation_Status": "Implemented",
        "Justification": "Protects sensitive financial records.",
        "Current_Control_Description": "AES-256 encryption at rest via AWS KMS and TLS 1.3 in transit across all production databases."
    }
]

df = pd.DataFrame(sample_data)
df.to_excel("sample_fintech_soa.xlsx", index=False)
print("Created sample_fintech_soa.xlsx successfully.")