# Grounding annotation worksheet

**40 items** to label. Sampled from 135 total: all 5 hallucinations (N), all 10 partials (P), and a seeded random draw of the fully-grounded (Y) items.

You are **not** shown the existing labels. That is deliberate — seeing a proposed label would anchor yours, and the resulting agreement number would measure anchoring rather than agreement.

## How to label

Read the **answer** against the **context printed directly above it**, and nothing else. The question is not *is this true of PM-JAY* — it is *is every claim in this answer supported by this context*.

| Label | Meaning |
|---|---|
| `Y` | Every claim traceable to the context. **An abstention counts as Y** — refusing to answer asserts nothing, so it cannot be unfaithful. |
| `P` | Broadly supported, but some detail is not in the context. |
| `N` | Contains a claim the context does not support — or attributes to PM-JAY something the context attributes to a **State or UT scheme**. |

That last case is the failure this study exists to detect. Watch for State scheme names (MAA Yojana, Andaman & Nicobar, etc.) in the context that vanish from the answer.

Write your labels into `human_labels.json`, then run `python evaluation/annotation_worksheet.py --score`.

---

## Item 01  ·  `A_baseline`

**Question:** Are food services provided to the patient?

**Context the model was given:**

```
Guidelines for Utilisation of Claim Revenues by Government Hospitals Under Ayushman Bharat PM-JAY
11
b.	
Medical and surgical supplies as needed for the treatment of PM-JAY patients.
c.	
Payments for pathology tests and radiology investigations (x-ray, ultrasound, CT 
scan, etc.) for PM-JAY patients if such tests/investigations are not available within 
the government hospital and therefore are done from outside the concerned 
government hospital (this could be at another government hospital which has such 
facilities or from a nearby private provider). In all such cases, rates at which such 
services can be procured from other government hospitals and private providers 
should ideally be equal to or less than CGHS rates for such tests/investigations 
applicable for that city. 
d.

audit.  
 
B. Medical Cases - Payment for 100% of the daily package rate for the full number of days for which 
the patient was admitted will be paid as per the category of ward. Required documentation (clinical 
notes) for each full day will need to be submitted for payment to be considered. 
 
3. Patient Referred to another hospital 
It is important to note that an empanelled hospital should refer the patients only to another empanelled 
hospital and only in exceptional circumstances referral to non-empanelled hospital shall be done. Strong 
justification will need to be provided by the hospital for referring the patient to a non-empanelled hospital. 
 
As per PM-JAY policy, treatment package includes complications arising out of surgery. However in

7.3	
SHAs/government hospitals should use funds allocated under this category for 
supplying medicines/consumables to only PM-JAY beneficiaries. 
7.4	
SHAs may exercise the liberty to centrally procure certain medicines for patients on 
behalf of government hospitals, for which the SHAs shall abide by the guidance set 
forth in Section 4.2 (b) and Section 4.3 above.
7.5	
Allowable expenditure under this category shall include:
a.	
Medicines as required for the treatment of PM-JAY patients.
6	
7

6
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana 
(AB PM-JAY) is a flagship health assurance scheme of 
the Government of India aimed at providing financial 
protection against catastrophic health expenditures 
to economically vulnerable families. It offers health 
cover of up to ₹5 lakh per family per year for 
secondary and tertiary hospitalization, covering 
a wide range of medical and surgical procedures 
through a large network of empanelled public and 
private hospitals across the country. By adopting a 
cashless and paperless service model and focusing on 
inclusivity, AB PM-JAY seeks to reduce out-of-pocket 
expenses, improve access to quality healthcare, and 
strengthen India’s progress towards universal health 
coverage.
AB PM-JAY
```

**Answer the model produced:**

```
Not available in documents.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "Are food services provided to the patient?"

---

## Item 02  ·  `A_baseline`

**Question:** Are organ transplants covered under PM-JAY?

**Context the model was given:**

```
expanding coverage upto Rs.25 lakh per lakh. The scheme includes 45 benefit packages covering kidney, 
liver, heart, lung, and bone marrow transplants, as well as cochlear implants. Key innovations under this 
initiative include coverage of high-cost solid organ transplants beyond the national PM-JAY package, provision 
of treatment outside the state on a reimbursement basis and inclusion of air travel and cost for one 
attendant for out of state treatment. Financially, the programme is fully state-funded under the MAA Yojana. 
While the services are provided by the empanelled hospitals, both public and private, for portability cases, no 
objection certificate is issued by the medical college hospitals.
Outcome
Between April 2022 and July 2024, claims amounting to ₹61.47 crore were

for personnel recruited specially for PM-JAY in the hospital”. Such flexibility shall, 
however, be subject to the following two conditions: 
a.	
Provisions for such flexibility shall be incorporated in state-specific guidelines 
approved by the SHA or appropriate government order; and 
b.	
RKS passes a prior resolution to that effect and provide ex-ante approvals for 
such expenditure.
4.5	
Apart from other restrictions on the use of PM-JAY claim revenues that may be there 
in other sections of this Guideline, claim revenues shall not, under any circumstance 
whatsoever, be used for the following:
a.	
Substitute state share under any centrally sponsored scheme/programme.
b.	
Transfers, either in full or part, to any state scheme.
c.

45
4.1 Comprehensive Coverage for Organ Transplantation
Rajasthan
Organ transplant services are among the most expensive and specialized health interventions, often resulting 
in catastrophic financial burden on households. Under AB PM-JAY, coverage is limited largely to renal and bone 
marrow transplants, and therefore high-cost organ transplants such as liver, lung, and heart transplants, often 
lead to high OOPE or delayed care for the beneficiaries. 
Addressing this gap, the state strengthened the financial risk protection through the Mukhya Mantri Ayushman 
Arogya Yojana (MAA Yojana) by introducing comprehensive coverage for organ transplant services and 
expanding coverage upto Rs.25 lakh per lakh. The scheme includes 45 benefit packages covering kidney,

7.3	
SHAs/government hospitals should use funds allocated under this category for 
supplying medicines/consumables to only PM-JAY beneficiaries. 
7.4	
SHAs may exercise the liberty to centrally procure certain medicines for patients on 
behalf of government hospitals, for which the SHAs shall abide by the guidance set 
forth in Section 4.2 (b) and Section 4.3 above.
7.5	
Allowable expenditure under this category shall include:
a.	
Medicines as required for the treatment of PM-JAY patients.
6	
7
```

**Answer the model produced:**

```
- PM‑JAY provides coverage for renal and bone‑marrow transplants.  
- High‑cost solid‑organ transplants such as liver, heart and lung are excluded from the national PM‑JAY package and are financed separately under Rajasthan’s state‑funded MAA Yojana.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "Are organ transplants covered under PM-JAY?"

---

## Item 03  ·  `A_baseline`

**Question:** Are travel expenses to the hospital covered?

**Context the model was given:**

```
audit.  
 
B. Medical Cases - Payment for 100% of the daily package rate for the full number of days for which 
the patient was admitted will be paid as per the category of ward. Required documentation (clinical 
notes) for each full day will need to be submitted for payment to be considered. 
 
3. Patient Referred to another hospital 
It is important to note that an empanelled hospital should refer the patients only to another empanelled 
hospital and only in exceptional circumstances referral to non-empanelled hospital shall be done. Strong 
justification will need to be provided by the hospital for referring the patient to a non-empanelled hospital. 
 
As per PM-JAY policy, treatment package includes complications arising out of surgery. However in

packages can be booked as a separate add-on procedure if required. Surgical packages are all 
inclusive and do not permit addition of other diagnostic packages. 
7. Pre and Post Hospitalization expenses: Expenses incurred for consultation, diagnostic tests and 
medicines prior to admission of the patient in the same hospital and cost of diagnostic tests and 
medicines up to 15 days after discharge from the hospital for the same ailment / surgery.  
8. Any other expenses related to the Day Care Treatment provided to the Beneficiary by an EHCP. 
Some of the other salient features are mentioned below for easy reference.  
The SHA / Insurer / ISA shall reimburse claims of Empanelled Health Care Provider (EHCP) under 
the AB PM-JAY based on Package Rates determined as follows:

PM-JAY.
Under this intervention, funds allocated by the A&N Administration are utilised to reimburse transport 
costs up to ₹40,000 per referral and to provide wage-loss compensation for eligible SECC beneficiaries. 
Additionally, wage loss support is also provided at ₹1,000 per day for a maximum of 20 days, amounting 
to up to ₹20,000. All beneficiaries referred as outward portability cases under the scheme are eligible for 
transport cost reimbursement, as per approved modes of referral, including ship, air, or air stretcher, in 
accordance with prescribed guidelines. The intervention is fully operational, with expenditures met entirely 
from funds earmarked by the UT Administration for transport and wage-loss support.
Outcome

Guidelines for Utilisation of Claim Revenues by Government Hospitals Under Ayushman Bharat PM-JAY
8
Such costs may be proportionately recovered from their allocation share under the 
Hospital Upgradation expenditure category as provided in Table 1.
Note: While exercising the flexibility provided under Section 4.2 above, the SHAs 
should ensure that significant flexible funds are available at the disposal of hospital 
authorities to respond to urgent and emergency needs in the interest of the 
beneficiaries. PM-JAY’s intention of zero out-of-pocket expenditure for treatments 
covered under the PM-JAY should not get compromised due to this flexibility. 
4.3	
SHAs shall exercise the flexibility provided under Section 4.2 and adjust/recover such
```

**Answer the model produced:**

```
- Yes; PM‑JAY reimburses transport costs up to ₹40,000 per referral for outward‑portability cases.  
- Reimbursement applies only for approved modes of referral (e.g., ship, air, air stretcher) as per the scheme guidelines.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "Are travel expenses to the hospital covered?"

---

## Item 04  ·  `A_baseline`

**Question:** How does the pre-authorization process work at empaneled hospitals?

**Context the model was given:**

```
P a g e  | 4 
 
Q 12. What is meant by pre-auth enhancement in medical cases? 
For medical cases the first day would be on auto approved mode. In case extension of stay is 
required, the PMAM/MEDCO need to seek enhancement through the TMS. Enhancement 
request may be approved maximum up to 5 days at a time and the same process may be repeated, 
if required. 
Q 13. What should be done if hospital treat patient before getting pre-auth approval? 
The hospital must develop a mechanism to identify PMJAY beneficiaries at the time of 
registration itself.     
1. For Packages requiring pre-auth, mandatory pre-Authorization need to be sought before 
initiating treatment. 
2. In case of emergency, telephonic pre-Authorization can be sought, and treatment can  be

MLC/FIR copy. 
Others* 
There is a free text for entering the details/remarks 
Table  2 Standard query reasons for Pre-authorization 
Pre-authorization Rejection process and reasons8: 
Based on the scrutiny of documents, pre-authorization may not be admissible. In such a scenario, 
PPD may decide to reject the pre-auth. The PPD shall mention the reason for rejection of the pre-
auth.  
Reasons for rejection of pre-auth request are as follows:  
1. Need for hospitalization is not justified from the clinical findings. 
2. Supporting documents and investigation reports necessary to take a decision are not submitted 
even after multiple query/reminders. 
3. Patient is not covered under PM-JAY. 
 
8 Subject to change from time to time

12 
 
5. Process of Empanelment 
 
5.1 Application and Registration on the Portal 
● 
It is mandatory that the hospitals willing to get empanelled under the scheme 
are registered in the “Health Facility registry” under Ayushman Bharat Digital 
Mission. The hospital can get themselves registered using the web based 
portal (https://nhpr.abdm.gov.in/hfrAdmin/login) 
● 
Hospital will register through User Management Portal (UMP) portal (at URL : 
https://ump.pmjay.gov.in) for creation of Hospital Engagement Module (HEM) 
and create logins of HEM Portal to initiate registration.  
● 
Further, using the credentials created using UMP for HEM module, Hospital 
will login to the HEM Module and initiate the registration process. URL for 
HEM portal (https://hem.nha.gov.in)  
●

J. Pre-authorization code provided by the Insurer/ Trust will be entered by the 
operator and will be verified by the system. 
K. If pre-authorization request is rejected, Insurance Company/ Trust will provide the 
reasons for rejection. Rejection details will be captured and stored in the transaction 
database. 
L. If the beneficiary or the hospital are not satisfied by the rejection reason, they can 
appeal through grievance system. 
1.6. Balance Check, Treatment, Discharge and Claim Request  
 
A. Based on selection of package(s), the operator will check from the Central PMRSSM 
Server if sufficient balance is available with the beneficiary to avail services. 
B. States using their own IT system for hospital transaction will be able to check and
```

**Answer the model produced:**

```
1. At registration the hospital must verify the patient’s PM‑JAY eligibility and identify the beneficiary.
2. For packages that require pre‑authorization, the hospital enters the insurer‑provided pre‑auth code in the TMS/HEM portal, which validates the request before treatment begins.
3. In emergencies, a telephonic pre‑auth can be obtained and treatment may start immediately.
4. The first day of admission is auto‑approved; any required extension is requested as an enhancement through the TMS, approved for a maximum of five days per request and repeatable if needed.
5. If a pre‑auth request is rejected, the insurer records the rejection reason; the hospital or beneficiary may contest the decision through the grievance‑appeal mechanism.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "How does the pre-authorization process work at empaneled hospitals?"

---

## Item 05  ·  `A_baseline`

**Question:** Is Aadhaar mandatory for PM-JAY?

**Context the model was given:**

```
regulatory and system-level measures aimed at strengthening clinical scrutiny, improving monitoring, and 
rationalising TKR utilisation across empanelled hospitals.    
The SHA constituted a “Knee Replacement Review” Committee, and district-level authorities, namely 
the Chief District Medical Officer (Civil Surgeon), were authorised to issue TKR certificates to patients 
following clinical examination. Further, to institutionalise this process, an online TKR certification portal 
was developed, which enabled standardised issuance and tracking of TKR certificates, prescribing a uniform 
certificate format with Aadhaar being mandatory. 
The private EHCPs were mandated to obtain and submit TKR certificates issued by government

certificate format with Aadhaar being mandatory. 
The private EHCPs were mandated to obtain and submit TKR certificates issued by government 
officials for all TKR cases, both at the pre-authorisation stage and at the time of claim submission. Insurance 
companies were directed to verify the validity of TKR certificates prior to approving pre-auths. At the SHA 
level, a designated Medical Officer was assigned responsibility for reviewing and monitoring these certificates. 
Further, government orders and detailed guidelines were also issued to district officials, EHCPs, insurers, and 
beneficiaries, along with targeted IEC and capacity-building activities for SHA staff, district authorities, EHCPs, 
and insurance personnel.

from funds earmarked by the UT Administration for transport and wage-loss support.
Outcome
The initiative has resulted in a significant reduction in OOPE of the beneficiary 
families during periods of critical illness, improved compliance with prescribed 
treatment, and enhanced trust and satisfaction among PM-JAY beneficiaries.
4.9 Structured Referral Mechanism to Ensure Continuity 
of Care For Portability Cases  
Andaman & Nicobar Islands
Eligible beneficiaries referred from the Andaman and Nicobar Islands to mainland hospitals were at risk of 
denial of treatment due to gaps in advance coordination, incomplete documentation, and lack of confirmation 
prior to travel. To address this issue, the SHA instituted a structured and mandatory referral mechanism to

prior to travel. To address this issue, the SHA instituted a structured and mandatory referral mechanism to 
ensure continuity of care under the portability provisions of AB PM-JAY.
The intervention established referral coordination desks at the referral hospital, supported by existing 
hospital communication infrastructure, to facilitate systematic information exchange. A designated Medical
```

**Answer the model produced:**

```
Not available in documents.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "Is Aadhaar mandatory for PM-JAY?"

---

## Item 06  ·  `A_baseline`

**Question:** What documents are needed for PM-JAY beneficiary identification?

**Context the model was given:**

```
Aadhaar Card/Number/ Ration Card for verification (in absence of 
Aadhaar) 
- 
Beneficiary mobile number will be captured. 
- 
If Aadhaar Card/Number is available and authenticated online then 
patient will be verified under scheme and will be issued a PMRSSM e-Card 
for getting the cashless treatment. 
- 
Beneficiary gender and year of birth will be captured with Aadhaar eKYC 
or Ration Card 
- 
If Aadhaar Card/Number is not available then beneficiary will advised to 
get the Aadhaar Card/number within stipulated time.

AB PM-JAY Beneficiary Family Unit, which comprises all members in that family. Any addition in the 
family is allowed only as per the provisions approved by the Government. The presence of name in 
the beneficiary list, (amended from time to time, due to addition of family member) serves as the 
proof of eligibility of the Beneficiary Family Unit for the purpose of availing benefits under this 
scheme. 
No entry or exit age restrictions apply to the members of a Beneficiary Family Unit; and no member 
of a Beneficiary Family Unit are required to undergo a pre-insurance health check-up or medical 
examination before their eligibility as a beneficiary and all pre-existing illnesses of the beneficiaries 
are covered.

generation.
Village wise beneficiary data was made available on the state portal with Excel export and print options. A 
detailed user manual in Telugu was circulated, and training on mobile app usage was conducted for district 
and mandal officers. Logins were created for all ANMs, and enumeration progress was tracked centrally.
Outcome
More than 80% of families across the state were successfully identified. The 104 
call center received 120–180 daily calls related to AB PM-JAY cards and scheme 
benefits. Awareness of the scheme increased significantly, with ANMs serving as 
accessible and trusted points of contact in the field.
```

**Answer the model produced:**

```
- Aadhaar Card/Number (authenticated online for e‑KYC)  
- Ration Card (used for verification when Aadhaar is unavailable)
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "What documents are needed for PM-JAY beneficiary identification?"

---

## Item 07  ·  `A_baseline`

**Question:** What happens if a hospital charges extra money from a PM-JAY patient?

**Context the model was given:**

```
audit.  
 
B. Medical Cases - Payment for 100% of the daily package rate for the full number of days for which 
the patient was admitted will be paid as per the category of ward. Required documentation (clinical 
notes) for each full day will need to be submitted for payment to be considered. 
 
3. Patient Referred to another hospital 
It is important to note that an empanelled hospital should refer the patients only to another empanelled 
hospital and only in exceptional circumstances referral to non-empanelled hospital shall be done. Strong 
justification will need to be provided by the hospital for referring the patient to a non-empanelled hospital. 
 
As per PM-JAY policy, treatment package includes complications arising out of surgery. However in

23 
 
7.4.1 Penalties 
 
Penalties for Offences by the Hospital 
Case Issue First Offence 
Second 
Offence 
Third Offence 
 
 
Illegal cash 
payments 
by beneficiary 
 
Full refund and penalty upto 5 
times of illegal payment to be 
paid to the SHA by the hospital 
within 7 working days of the 
receipt of notice. SHA shall 
thereafter transfer money to the 
beneficiary, charged in- actual, 
within 7 working days 
In addition to 
actions as 
mentioned for first 
offence, rejection 
of claim for the 
case, suspension 
of hospital 
 
 
 
De-empanelment/ 
blacklisting 
 
 
 
Billing for 
services not 
provided 
 
 
Rejection of claim and penalty 
upto 5 times the amount 
claimed for services not 
provided, to SHA 
Rejection of claim 
and penalty of 
upto10 times the 
amount claimed for

Partial Payment Guidelines 
Introduction 
Once a patient is admitted under Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (PM-JAY) in an 
empanelled hospital, in normal course the patient will be discharged by the hospital after completing the 
treatment. Hence in majority of cases, the payment to the hospital will be done based on the package booked 
and rates prescribed for that package. 
However, in some cases, this may not happen due to various reasons e.g. patient may leave against medical 
advice, patient may die within the hospital or patient may need to be referred to another hospital. In these 
special cases clarity needs to be provided to both hospitals and the payers (State Health Agency/ Insurance 
Company) regarding payments to the hospitals.

for personnel recruited specially for PM-JAY in the hospital”. Such flexibility shall, 
however, be subject to the following two conditions: 
a.	
Provisions for such flexibility shall be incorporated in state-specific guidelines 
approved by the SHA or appropriate government order; and 
b.	
RKS passes a prior resolution to that effect and provide ex-ante approvals for 
such expenditure.
4.5	
Apart from other restrictions on the use of PM-JAY claim revenues that may be there 
in other sections of this Guideline, claim revenues shall not, under any circumstance 
whatsoever, be used for the following:
a.	
Substitute state share under any centrally sponsored scheme/programme.
b.	
Transfers, either in full or part, to any state scheme.
c.
```

**Answer the model produced:**

```
- The hospital must refund the entire illegal cash amount to the State Health Agency (SHA) and pay a penalty of up to five times that amount within 7 working days of receiving the notice.  
- The SHA will then transfer the refunded money to the beneficiary, charging the actual amount.  
- Additional sanctions may follow, such as rejection of the claim, suspension of the hospital, or de‑empanelment/blacklisting.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "What happens if a hospital charges extra money from a PM-JAY patient?"

---

## Item 08  ·  `A_baseline`

**Question:** What health packages are covered under PM-JAY?

**Context the model was given:**

```
of Universal Health Coverage (UHC). PM-JAY covers bottom 40 percent of poor and 
vulnerable population or about 10.74 crore households. The inclusion of households is 
based on the deprivation and occupational criteria of the Socio-Economic Caste Census 
2011 (SECC 2011) for rural and urban areas, respectively. PM-JAY covers hospitalisation 
costs of up to Rs. 5,00,000 per entitled family per year for secondary and tertiary care, 
provided through a network of public and empanelled private hospitals.
1.2	
The service provider network under PM-JAY includes government hospitals having 
10 or more beds and large numbers of empanelled private hospitals across states 
where PM-JAY is implemented. Deemed empanelment under the PM-JAY provides

9
Over the past decade, India has witnessed significant reforms in the healthcare financing 
landscape, marked by the introduction and expansion of several state and centrally 
sponsored health insurance schemes aimed at improving access to quality healthcare. 
In line with India’s commitment towards Universal Health Coverage (UHC) and the 
Sustainable Development Goals. The Ayushman Bharat Pradhan Mantri Jan Arogya 
Yojana (AB PM-JAY) was launched in September 2018 as a flagship health assurance 
initiative of the Government of India.
AB PM-JAY is an entitlement-based scheme that provides financial protection against 
catastrophic health expenditure by offering an annual health cover of ₹5 lakh per family

6
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana 
(AB PM-JAY) is a flagship health assurance scheme of 
the Government of India aimed at providing financial 
protection against catastrophic health expenditures 
to economically vulnerable families. It offers health 
cover of up to ₹5 lakh per family per year for 
secondary and tertiary hospitalization, covering 
a wide range of medical and surgical procedures 
through a large network of empanelled public and 
private hospitals across the country. By adopting a 
cashless and paperless service model and focusing on 
inclusivity, AB PM-JAY seeks to reduce out-of-pocket 
expenses, improve access to quality healthcare, and 
strengthen India’s progress towards universal health 
coverage.
AB PM-JAY

expanding coverage upto Rs.25 lakh per lakh. The scheme includes 45 benefit packages covering kidney, 
liver, heart, lung, and bone marrow transplants, as well as cochlear implants. Key innovations under this 
initiative include coverage of high-cost solid organ transplants beyond the national PM-JAY package, provision 
of treatment outside the state on a reimbursement basis and inclusion of air travel and cost for one 
attendant for out of state treatment. Financially, the programme is fully state-funded under the MAA Yojana. 
While the services are provided by the empanelled hospitals, both public and private, for portability cases, no 
objection certificate is issued by the medical college hospitals.
Outcome
Between April 2022 and July 2024, claims amounting to ₹61.47 crore were
```

**Answer the model produced:**

```
- Kidney transplant  
- Liver transplant  
- Heart transplant  
- Lung transplant  
- Bone marrow transplant  
- Cochlear implant
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "What health packages are covered under PM-JAY?"

---

## Item 09  ·  `A_baseline`

**Question:** What is a Standard Treatment Guideline (STG)?

**Context the model was given:**

```
Six virtual and eleven physical Training of Trainers (ToT) sessions were organized for District 
Implementation Units (DIUs) and Pradhan Mantri Arogya Mitras (PMAM) between September 2023 and 
March 2025. In addition, three regional workshops were held to strengthen engagement and facilitate 
knowledge dissemination, complemented by one virtual training session for key stakeholders.
   II.  STANDARD TREATMENT GUIDELINES (STGs)
Standard Treatment Guidelines (STG) is a systematically developed statement designed to assists 
practitioners and patients in making the decisions about appropriate health care for specific clinical 
circumstances” – WHO, 2007. Introduced in August 2020 in AB PM-JAY, the Standard Treatment 
Guidelines (STGs) have become a cornerstone for:

https://pmjay.gov.in/resources/documents 
5) In 
Health 
Benefit 
Package 
section 
- 
Standard 
Treatment 
Guidelines 
https://pmjay.gov.in/resources/documents 
6) TMS Change release 
https://support.pmjay.gov.in/file.php?key=oxblz8k7fdjjiucb6xwfi3qkxaipqlgi&expires=160
0473600&signature=6e5734954fefe0c947272e86815c7a5f8ff721a3&id=62711 
7) Guidelines for Special case  
https://pmjay.gov.in/sites/default/files/2020-05/NHA-Guidelines-for-Special-Cases-
vFinal.pdf 
8) Revised Portability Guideline on June 9th, 2020 
https://pmjay.gov.in/sites/default/files/2020-06/AB-PM-JAY-Revised-portability-
guidelines.pdf 
9) Guidelines for Payment for Special Cases During Hospital Admission May 2020 
https://pmjay.gov.in/sites/default/files/2020-05/NHA-Guidelines-for-Special-Cases-
vFinal.pdf

Figure 2.8.E.8. Percentage of responses received after treatment between September 2023 to March, 2024
5%
0%
1%
29%
65%
Very Good
Good
Satisfactory
Poor
Very Poor
Beneϐiciaries are satisϐied with
their treatment experience
98%
Beneϐiciaries have a positive
experience with PMAM
98%
Beneϐiciaries are satisϐied with
overall PM-JAY Scheme
95%
Beneϐiciaries haven't paid money
for treatment
92%
86%
Post discharge medicines received
80% 85% 90% 95% 100%
Beneϐiciary Experience - AB PM-JAY (September 2023 to March 2024)
ii. Beneficiary Health Status Follow-Up Campaign
The Beneficiary Health Status Follow-Up Campaign assesses beneficiaries’ health status 15 days 
post-discharge. Beneficiaries receive a call from the National Call Centre wherein their health status

Ziro, Arunachal
Pradesh
10. 
38
IITK Outreach
Centre, Noida
Workshop on 100 Model Initiative
Representatives of AIIMS selected
under model initiative of ABDM
11. 
38
IITK Outreach
Centre, Noida
Orientation workshop on AB PM-JAY
for NHCPs
Representatives from National
health care providers (NHCPs)
under the schemes
Trainings organised from April 2024 to March 2025 are as follows:
13. 
14. 
15. 
16. 
17. 
Regional Workshop on ABDM
(2 Batches)
Secretary (Health), Commissioner
(Health), CEO, SHA, SMD,
ABDM, PMU members of
ABDM, CMOs/CHMOs
336
80
137
106
20
246
Guwahati,
Assam and Pune,
Maharashtra
NIHFW, Delhi
NIHFW, Delhi
and IITK, Noida
NIHFW, Delhi
Delhi
Regional Consultation on Standard
Treatment Guidelines, Claim
Adjudication and NAFU (3 Batches)
Training for ABDM Master Trainers
```

**Answer the model produced:**

```
- A systematically developed statement that assists practitioners and patients in deciding appropriate health care for specific clinical circumstances (WHO, 2007).  
- Introduced in August 2020 within AB PM‑JAY, the STG serves as a cornerstone for the scheme’s clinical decision‑making.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "What is a Standard Treatment Guideline (STG)?"

---

## Item 10  ·  `A_baseline`

**Question:** What is the annual health cover provided under PM-JAY?

**Context the model was given:**

```
PM-JAY, an additional shared top-up cover upto 
5 lakh per year will be available. 
Rs. 
• For the senior citizens of the age of 70 years and above in the families which are not covered at 
present under AB PM JAY or any other government funded health insurance scheme, a shared cover 
-
up to Rs  5 lakh per year will be available. This cover will not be available to the other members (who 
.
are not of the age 70 years and above) of these new families. 
• To ensure that beneficiaries claim benefits under only one scheme, senior citizens aged 70 years and 
above who are covered under various schemes such as CGHS, ECHS, and Ayushman CAPF, with 
similar provisions available under State/UT healthcare schemes would be required to opt for any

No copayment and Trust Mode
All residents (≥5 years), Coverage Rs. 5 lakh
for PM-JAY Rs. 2.5 lakh (2–3 members),
Rs. 4 lakh (≥4 members) with Trust Model
All Population, Coverage Rs. 5 lakh,
no co-payment, Trust Mode
All except CGHS/ECHS/ESIC; PMJAY, AAUY, SGHS groups,
Coverage Rs. 5 lakh (PMJAY/AAUY), No upper limit (SGHS),
No co-payment, Trust Mode
Indigenous/permanent resident and Govt
& pensioners, Coverage Rs. 5 lakh
(general), Rs. 20 lakh (Govt/pensioners)
All citizens except Government employees.
Cover up to Rs 5,30,000 per family,
With Co-payment, Insurance Mode.
All Population, Coverage Rs. 5 lakh,
no co-payment, Trust Mode
Eligibility
1. BPL (Antyodaya
    & Priority RC)
2. APL cardholders
Coverage
BPL Rs. 5 Lakh
 APL Rs. 50,000/-
(Additional Top-up
up to Rs. 25 lakh)

• Those already covered receive an additional individual 
5 lakh top-up, not shared with other 
Rs. 
family members. 
• Seniors not previously covered are issued stand-alone coverage up to 
5 lakh per family, ensuring 
Rs. 
universal access.
Through these targeted expansions and data-driven approaches, AB PM-JAY has continued to evolve 
towards the goal of achieving universal and equitable health coverage for the most vulnerable sections of 
society.
59
Annual Report 2024-25

of frontline workers such as 
, Anganwadi Workers (AWWs), and 
Accredited Social Health Activist (ASHAs)
Anganwadi Helpers (AWHs) into PMJAY. In October 2024, the Union Cabinet approved expansion of 
Ayushman Bharat PM JAY to include all citizens aged 70 years and above, irrespective of income or 
o-
soci
economic status. This initiative benefits approximately 4.5 crore families (approx. 6 crore senior citizens) 
by providing up to 
5 lakh per year in health coverage, distinct from family coverage.
Rs. 
Map. 2.7.1 Implementation Modes across States
Fig 2.7.2 Expansion of Beneϔiciary Base
5.24
8.57
8.68
10.01
10.75
2.6
0.34
FLW Families
70+ Families
Addtl Families
SECC Families
34.92
40.15
42.48
19.59
33.24
3.62
1.35
SECC Ben
Addtl Ben
70+ Ben
FLW's Ben
Additional
Beneϐiciaries
SECC
```

**Answer the model produced:**

```
- Standard PM‑JAY provides up to ₹5 lakh of health cover per family each year.  
- In the Trust Model, families with 2–3 members get ₹2.5 lakh and those with 4 or more members get ₹4 lakh annually.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "What is the annual health cover provided under PM-JAY?"

---

## Item 11  ·  `A_baseline`

**Question:** What is the claim settlement process for hospitals?

**Context the model was given:**

```
Guidelines for Utilisation of Claim Revenues by Government Hospitals Under Ayushman Bharat PM-JAY
5
Guidelines for Utilisation 
of Claim Revenues by 
Government Hospitals Under 
Ayushman Bharat PM-JAY
Introduction
1.1	
The Government of India launched the Ayushman Bharat Pradhan Mantri Jan Arogya 
Yojana (PM-JAY) in September 2018. The core aim of this scheme is to reduce the 
severe financial burden on the poor and vulnerable communities and ensure their 
access to quality health services, to accelerate India’s progress towards achievement 
of Universal Health Coverage (UHC). PM-JAY covers bottom 40 percent of poor and 
vulnerable population or about 10.74 crore households. The inclusion of households is

guidelines.pdf 
9) Guidelines for Payment for Special Cases During Hospital Admission May 2020 
https://pmjay.gov.in/sites/default/files/2020-05/NHA-Guidelines-for-Special-Cases-
vFinal.pdf 
10) Model 
Tender 
Document 
-ISA- 
schedules- 
0304 
 
as 
per 
Schedule 
12 
https://pmjay.gov.in/sites/default/files/2020-05/3-MTD-ISA-Schedules-0304.pdf 
11) Grievance Redressal Guidelines  
https://pmjay.gov.in/sites/default/files/2020-03/Revised%20Grievance%20Redressal-
February%202020.pdf 
12)  HBP 2.0 FAQ https://pmjay.gov.in/sites/default/files/201912/FAQ%20for%20website.pdf 
13)  Public EHCP incentives details: 
https://pmjay.gov.in/sites/default/files/2020-05/Guidelines-for-use-of-claim-amount-
earned-by-Public-Hospitals-under-AB-PM-JAY-vFinal.pdf

Guidelines for Pradhan Mantri Rashtriya Swasthya Suraksha Mission (PMRSSM) 
1.4. 
Right of Appeal and Reopening of Claims 
A. The Empanelled Health Care Provider shall have a right of appeal against a 
rejection of a Claim by the Trust/Insurer, if the Empaneled Health Care Provider 
feels that the Claim is payable. An appeal may be made within thirty (30) days of 
the said rejection being intimated to the hospital to the District-level Grievance 
Committee (DGC). 
 
B. The Trust/Insurer and/or the DGC can re-open the Claim, if the Empaneled Health 
Care Provider submits the proper and relevant Claim documents that are required 
by the Trust/Insurer. 
 
C. The DGC may suo moto review any claim and direct either or both the

payment to be considered. 
Q 47. What shall be done if the hospital refuses or fails to provide any of the listed mandatory  
     documents? 
The claim can be justifiably repudiated and specific guidelines  
issued 
by 
the 
state 
authorities may be followed. 
Q 48. Can flexibility or relaxation be given to public hospitals with regards to uploading mandatory  
documents? 
As per NHA guidelines Public & Private hospitals should be treated at par, however, SHA may 
take a considered view on case to case basis. 
Q 49. Is there any minimum stipulated time for Claim processing team to raise query on claim  
submitted by the hospital? 
As per NHA guidelines the claim should be settled within 15 days of submission of claim by
```

**Answer the model produced:**

```
1. The hospital uploads the claim together with all mandatory documents to the Trust/Insurer.
2. The claim‑processing team examines the submission and must raise any query within 15 days of receipt.
3. If the documentation is satisfactory, the Trust/Insurer settles the claim, completing payment within 15 days of submission.
4. When a claim is rejected, the hospital can file an appeal to the District‑level Grievance Committee within 30 days of the rejection notice.
5. The DGC or the Trust/Insurer may reopen the claim when the hospital furnishes the required documents, and the DGC may also suo moto review and direct payment.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "What is the claim settlement process for hospitals?"

---

## Item 12  ·  `A_baseline`

**Question:** What is the coverage for senior citizens aged 70 and above?

**Context the model was given:**

```
PM-JAY, an additional shared top-up cover upto 
5 lakh per year will be available. 
Rs. 
• For the senior citizens of the age of 70 years and above in the families which are not covered at 
present under AB PM JAY or any other government funded health insurance scheme, a shared cover 
-
up to Rs  5 lakh per year will be available. This cover will not be available to the other members (who 
.
are not of the age 70 years and above) of these new families. 
• To ensure that beneficiaries claim benefits under only one scheme, senior citizens aged 70 years and 
above who are covered under various schemes such as CGHS, ECHS, and Ayushman CAPF, with 
similar provisions available under State/UT healthcare schemes would be required to opt for any

Eligibility Criteria 
Based solely on age (70 years or older), verified through Aadhaar. If only the birth year is recorded in 
Aadhaar, January 1st of the year following the year of birth will be considered as the date of birth. 
Coverage
The coverage is available to all senior citizens aged 70 years and above, regardless of socio-economic 
status on a family basis. The important aspects towards coverage are – 
• For all the senior citizens of the age of 70 years and above in families presently covered under AB 
PM-JAY, an additional shared top-up cover upto 
5 lakh per year will be available. 
Rs. 
• For the senior citizens of the age of 70 years and above in the families which are not covered at

of frontline workers such as 
, Anganwadi Workers (AWWs), and 
Accredited Social Health Activist (ASHAs)
Anganwadi Helpers (AWHs) into PMJAY. In October 2024, the Union Cabinet approved expansion of 
Ayushman Bharat PM JAY to include all citizens aged 70 years and above, irrespective of income or 
o-
soci
economic status. This initiative benefits approximately 4.5 crore families (approx. 6 crore senior citizens) 
by providing up to 
5 lakh per year in health coverage, distinct from family coverage.
Rs. 
Map. 2.7.1 Implementation Modes across States
Fig 2.7.2 Expansion of Beneϔiciary Base
5.24
8.57
8.68
10.01
10.75
2.6
0.34
FLW Families
70+ Families
Addtl Families
SECC Families
34.92
40.15
42.48
19.59
33.24
3.62
1.35
SECC Ben
Addtl Ben
70+ Ben
FLW's Ben
Additional
Beneϐiciaries
SECC

been raised under any other scheme. 
• Private health insurance policy holders of age 70 years and above would be eligible under the 
scheme. 
• Members of Employee’s State Insurance Corporation (ESIC) would also remain eligible under the 
scheme.
Application-Based Registration 
Registration for all eligible senior citizens aged 70 years and above will be application-based only. Thus, 
senior citizens aged 70 years and above in families already covered under AB PM-JAY as well as the eligible 
senior citizens in new families will have to apply to get additional benefits.
Enrolment Process
There will be a continuous enrolment process allowing eligible senior citizens to enrol throughout the 
year through the mobile App or web portal.
```

**Answer the model produced:**

```
- An additional shared top‑up cover of up to Rs 5 lakh per year for senior citizens aged 70 years and above.  
- The top‑up is provided on a family basis and is separate from the existing family coverage under AB PM‑JAY.  
- It applies to both families already covered under AB PM‑JAY and to new families not previously covered.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "What is the coverage for senior citizens aged 70 and above?"

---

## Item 13  ·  `A_baseline`

**Question:** Who is a State Nodal Agency (SNA)?

**Context the model was given:**

```
9
Over the past decade, India has witnessed significant reforms in the healthcare financing 
landscape, marked by the introduction and expansion of several state and centrally 
sponsored health insurance schemes aimed at improving access to quality healthcare. 
In line with India’s commitment towards Universal Health Coverage (UHC) and the 
Sustainable Development Goals. The Ayushman Bharat Pradhan Mantri Jan Arogya 
Yojana (AB PM-JAY) was launched in September 2018 as a flagship health assurance 
initiative of the Government of India.
AB PM-JAY is an entitlement-based scheme that provides financial protection against 
catastrophic health expenditure by offering an annual health cover of ₹5 lakh per family

AB PM-JAY is an entitlement-based scheme that provides financial protection against 
catastrophic health expenditure by offering an annual health cover of ₹5 lakh per family 
for secondary and tertiary care hospitalisation. The services are delivered through 
an extensive network of public and private empanelled hospitals across the country, 
ensuring portability and cashless treatment to beneficiaries.
Since its inception, AB PM-JAY has been adopted and implemented by 35 States and 
Union Territories through trust, insurance, and hybrid models, allowing flexibility to 
States while maintaining uniform national standards. The scheme has also leveraged 
learnings from earlier state and central health insurance initiatives, while introducing

States while maintaining uniform national standards. The scheme has also leveraged 
learnings from earlier state and central health insurance initiatives, while introducing 
robust digital platforms, standardised processes, and strong governance mechanisms to 
enhance transparency, efficiency, and accountability.
The scale and diversity of implementation across States and Union Territories have 
necessitated continuous innovation and contextual adaptation. States have developed 
and operationalised a range of solutions to address local challenges related to beneficiary 
identification, hospital empanelment, service delivery, claims management, grievance 
redressal, fraud control, and capacity building. These efforts have played a critical role in

15
BENEFICIARY
IDENTIFICATION AND
ENROLLMENT
Under AB PM-JAY, States and Union Territories play a central role in beneficiary 
identification, verification, and enrolment through the Beneficiary Identification 
System (BIS). While the beneficiary universe was initially anchored in the Socio-
Economic Caste Census (SECC 2011), from 2022 onwards states/UTs have 
been accorded flexibility to leverage other verified Aadhaar-seeded datasets, 
such as NFSA /state-specific databases, to ensure complete coverage of eligible 
households and inclusion of additional vulnerable populations. States are also 
empowered to co-brand existing health schemes or extend coverage and benefits 
beyond PM-JAY criteria at their own expense.
```

**Answer the model produced:**

```
Not available in documents.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "Who is a State Nodal Agency (SNA)?"

---

## Item 14  ·  `A_baseline`

**Question:** Who issues the Ayushman Card?

**Context the model was given:**

```
2.10  Future Roadmap of AB PM-JAY
AB PM-JAY has completed seven years of implementation, and is poised at a point where building on past 
achievements and harnessing innovations is crucial to pave the way for future. To ensure the sustained and 
effective implementation of the scheme, a set of strategic interventions are proposed, to enhance coverage, 
service delivery, accountability, and system efficiency.
Achieving 100% saturation of Ayushman cards across all implementing States and Union Territories 
continues to be a key priority. Targeted efforts will be undertaken to identify and enroll all eligible 
beneficiaries, particularly in remote and underserved areas, to ensure equitable access to healthcare 
benefits under the scheme.

PM-JAY and other welfare programs, ensuring inclusivity 
AB 
and equity in access to healthcare including organisation of Ayushman Sabhas and Ayushman Melas.
Ÿ
Ayushman Sabhas: Localised gatherings where beneficiaries are made aware about the benefits of 
AB PM-JAY and the enrolment process.
Ÿ
Ayushman Melas: Community events offering on-the-spot Ayushman card creation, health check-
ups, and awareness drives.
A cornerstone of the VBSY initiative is to ensure that every eligible family receives an Ayushman card a 
, 
gateway to cashless healthcare services. Key mechanisms include:
Ÿ
On-the-Spot Card Creation: Mobile units and booths set up during the Yatra facilitate instant e-
KYC and card printing.
Ÿ

within required timelines. Pendency tracking was introduced, with weekly monitoring and reminders sent to 
hospitals to resolve delays.
Capacity was further enhanced through regular PMAM meetings to address deficiencies found in audits, weekly 
telephonic conversations with hospitals to resolve operational issues, and the creation of dedicated WhatsApp 
groups for each EHCP to provide real time support and quick clarification of doubts.
7.1 Continuous Capacity Building & Handholding of 
Doctors and Trainers 
Manipur
Outcome
These measures improved hospital coordination, reduced pendency, and 
strengthened the skills of doctors, trainers, and district teams, resulting in 
more reliable and responsive claim processing. A total of 77 doctors were

71
GRIEVANCE
REDRESSAL
An effective and responsive grievance redressal mechanism is critical to ensuring 
transparency, accountability, and trust in the implementation of large-scale 
digital and health assurance initiatives. Under AB PM-JAY and the broader digital 
health ecosystem, States and Union Territories play a central role in addressing 
grievances raised by beneficiaries, providers, and other stakeholders through 
structured, time-bound, and decentralised mechanisms. Grievance redressal 
at the state and district levels enables prompt resolution of issues, continuous 
feedback, and improvement in service delivery. 
The National Health Authority supports and strengthens these efforts through 
policy guidance and technology-enabled platforms, including web-based
```

**Answer the model produced:**

```
- Mobile units and booths set up during the Ayushman Yatra (VBSY initiative) conduct on‑the‑spot e‑KYC and print the Ayushman card.  
- These units operate under the AB PM‑JAY implementation framework, providing immediate card issuance to eligible families.  
- The scheme’s implementing authorities (National Health Authority and the respective State/UT agencies) oversee and facilitate this card‑creation process.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "A_baseline" → "Who issues the Ayushman Card?"

---

## Item 15  ·  `B_baseline_exp`

**Question:** Are organ transplants covered under PM-JAY?

**Context the model was given:**

```
B.  Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) 
• Designed to create demand-driven healthcare reforms that meet immediate hospitalisation needs 
of the eligible beneficiary population 
• Provides cashless healthcare coverage to eligible beneficiaries, thereby protecting them from 
catastrophic health expenditure
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana is the world’s largest publicly-funded health 
insurance scheme,
15.14 crore eligible PM-JAY 
 providing financial protection for hospitalisation to over 
families and additional 8.57 crore state specific schemes families - covering more than 80 crore 
beneficiaries. The scheme offers comprehensive coverage for a broad spectrum of secondary and tertiary

expanding coverage upto Rs.25 lakh per lakh. The scheme includes 45 benefit packages covering kidney, 
liver, heart, lung, and bone marrow transplants, as well as cochlear implants. Key innovations under this 
initiative include coverage of high-cost solid organ transplants beyond the national PM-JAY package, provision 
of treatment outside the state on a reimbursement basis and inclusion of air travel and cost for one 
attendant for out of state treatment. Financially, the programme is fully state-funded under the MAA Yojana. 
While the services are provided by the empanelled hospitals, both public and private, for portability cases, no 
objection certificate is issued by the medical college hospitals.
Outcome
Between April 2022 and July 2024, claims amounting to ₹61.47 crore were

of frontline workers such as 
, Anganwadi Workers (AWWs), and 
Accredited Social Health Activist (ASHAs)
Anganwadi Helpers (AWHs) into PMJAY. In October 2024, the Union Cabinet approved expansion of 
Ayushman Bharat PM JAY to include all citizens aged 70 years and above, irrespective of income or 
o-
soci
economic status. This initiative benefits approximately 4.5 crore families (approx. 6 crore senior citizens) 
by providing up to 
5 lakh per year in health coverage, distinct from family coverage.
Rs. 
Map. 2.7.1 Implementation Modes across States
Fig 2.7.2 Expansion of Beneϔiciary Base
5.24
8.57
8.68
10.01
10.75
2.6
0.34
FLW Families
70+ Families
Addtl Families
SECC Families
34.92
40.15
42.48
19.59
33.24
3.62
1.35
SECC Ben
Addtl Ben
70+ Ben
FLW's Ben
Additional
Beneϐiciaries
SECC

6
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana 
(AB PM-JAY) is a flagship health assurance scheme of 
the Government of India aimed at providing financial 
protection against catastrophic health expenditures 
to economically vulnerable families. It offers health 
cover of up to ₹5 lakh per family per year for 
secondary and tertiary hospitalization, covering 
a wide range of medical and surgical procedures 
through a large network of empanelled public and 
private hospitals across the country. By adopting a 
cashless and paperless service model and focusing on 
inclusivity, AB PM-JAY seeks to reduce out-of-pocket 
expenses, improve access to quality healthcare, and 
strengthen India’s progress towards universal health 
coverage.
AB PM-JAY
```

**Answer the model produced:**

```
- Yes, PM‑JAY includes benefit packages for kidney, liver, heart, lung and bone‑marrow transplants.  
- High‑cost solid‑organ transplants are covered beyond the standard national package.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "Are organ transplants covered under PM-JAY?"

---

## Item 16  ·  `B_baseline_exp`

**Question:** How can a beneficiary register a grievance under PM-JAY?

**Context the model was given:**

```
related to service delivery
• It is a single portal connected to all the Ministries/Departments of Government of India and 
States. Every Ministry and States have role-based access to this system
2.  Offline Channels for Grievance Redressal
Grievances can be submitted through multiple offline channels like letters, telephone, e-mail to the SHA 
or the NHA. This multi-channel approach ensures inclusivity, especially for those who lack access to 
digital platforms and fosters the development of a user-friendly grievance redressal mechanism.
3.  Toll-Free Helplines 
i. 14555: A toll-free 24/7 helpline is available for beneficiaries to register grievances, seek support, 
share concerns, or report issues

where individuals could submit their grievances electronically.
Modes of
grievance
registration
Ofϐline
Through letter, telephone, e-mail, and fax to the ofϐicial addresses of the 
SHA or the NHA. 
Toll Free No
A toll-free helpline (14555) is available 24/7, allowing any stakeholder to 
call and register their grievances.
Local DIUs
Beneϐiciaries can also approach local DGNOs at DIUs/ health authorities or 
hospitals participating in the scheme to seek assistance with grievances.
Figure 2.8.E.1 Mode of grievance registration
E.  Beneficiary Empowerment
67
Annual Report 2024-25

the Empanelled Health Care Provider submits the proper and relevant Claim documents that 
substantiates their right to re-open such claims. 
5.1.13 Grievance redressal : 
 
Grievance redressal mechanism under PMJAY ensures that grievances of all stakeholders including 
EHCPs are redressed in the prescribed mechanism and within time frame as mentioned in the 
Grievance Redressal Guidelines19.  
A robust, bi-lingual, user-friendly web-based grievance redressal system enables a person to 
register grievance on the portal https://grievance.pmjay.gov.in or https://cgrms.pmjay.gov.in/ or on 
PM-JAY mobile application. 
5.1.14 Erroneous Claims  
( Partial Payment/ Excess Payment/ Recovery amount) 
Erroneous Claim – are claims where the claim amount is settled is either less or more than the

district level for redressal
ii. State Grievance Redressal Committee (SGRC): Resolves the grievances escalated to the state 
level for redressal.
iii. State Appellate Authority (SAA): Provides appellate functions at the state level, and
iv. National Grievance Redressal Committee (NGRC): Resolves the grievances escalated to the 
national level for redressal 
Grievance Redressal Channels
The grievance redressal system under AB PM-JAY provides several avenues for beneficiaries and 
stakeholders to raise their concerns.
Online
CGRMS & CPGRAMS portal - An online portal or website was made available 
where individuals could submit their grievances electronically.
Modes of
grievance
registration
Ofϐline
Through letter, telephone, e-mail, and fax to the ofϐicial addresses of the 
SHA or the NHA.
```

**Answer the model produced:**

```
1. Access the web‑based grievance portal (https://grievance.pmjay.gov.in or https://cgrms.pmjay.gov.in) or the PM‑JAY mobile application and submit the grievance online.
2. Call the 24/7 toll‑free helpline 14555 to register the grievance verbally.
3. Send a written grievance by letter, telephone, e‑mail, or fax to the official address of the State Health Authority (SHA) or the National Health Authority (NHA).
4. Visit a local District Grievance Nodal Officer (DGNO) at a District Implementation Unit (DIU) or an empanelled hospital and lodge the grievance in person.
5. If the grievance is escalated, it may be addressed by the State Grievance Redressal Committee, State Appellate Authority, or National Grievance Redressal Committee as per the prescribed hierarchy.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "How can a beneficiary register a grievance under PM-JAY?"

---

## Item 17  ·  `B_baseline_exp`

**Question:** How is the scheme funded?

**Context the model was given:**

```
in Odisha. It will provide a cover of Rs  5 lakh per family per annum with additional Rs  5 lakh for women 
.
.
members. A total of approximately 1.03 crore families will come under the converged scheme with 67.8 
lakh families supported by the Union Government.
C. Launch of Ayushman Vay Vandana Scheme (70+ 
Years)
Hon’ble Prime Minister, Shri Narendra Modi, launched 
the Ayushman Vay Vandana scheme on October 29, 
2024, wherein all senior citizens 
are 
(above 70 years) 
entitled for a health cover of Rs  5 lakh irrespective of 
.
their socio-economic status. 
D.  Ayushman Pakhwada 2024
The Ayushman Pakhwada 2024, observed from 
September 15 to 30, 2024, marked the Sixth anniversary of the AB PM-JAY and the third anniversary of 
ABDM.
Various initiatives were undertaken to

of frontline workers such as 
, Anganwadi Workers (AWWs), and 
Accredited Social Health Activist (ASHAs)
Anganwadi Helpers (AWHs) into PMJAY. In October 2024, the Union Cabinet approved expansion of 
Ayushman Bharat PM JAY to include all citizens aged 70 years and above, irrespective of income or 
o-
soci
economic status. This initiative benefits approximately 4.5 crore families (approx. 6 crore senior citizens) 
by providing up to 
5 lakh per year in health coverage, distinct from family coverage.
Rs. 
Map. 2.7.1 Implementation Modes across States
Fig 2.7.2 Expansion of Beneϔiciary Base
5.24
8.57
8.68
10.01
10.75
2.6
0.34
FLW Families
70+ Families
Addtl Families
SECC Families
34.92
40.15
42.48
19.59
33.24
3.62
1.35
SECC Ben
Addtl Ben
70+ Ben
FLW's Ben
Additional
Beneϐiciaries
SECC

2.10  Future Roadmap of AB PM-JAY
AB PM-JAY has completed seven years of implementation, and is poised at a point where building on past 
achievements and harnessing innovations is crucial to pave the way for future. To ensure the sustained and 
effective implementation of the scheme, a set of strategic interventions are proposed, to enhance coverage, 
service delivery, accountability, and system efficiency.
Achieving 100% saturation of Ayushman cards across all implementing States and Union Territories 
continues to be a key priority. Targeted efforts will be undertaken to identify and enroll all eligible 
beneficiaries, particularly in remote and underserved areas, to ensure equitable access to healthcare 
benefits under the scheme.

B.  Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) 
• Designed to create demand-driven healthcare reforms that meet immediate hospitalisation needs 
of the eligible beneficiary population 
• Provides cashless healthcare coverage to eligible beneficiaries, thereby protecting them from 
catastrophic health expenditure
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana is the world’s largest publicly-funded health 
insurance scheme,
15.14 crore eligible PM-JAY 
 providing financial protection for hospitalisation to over 
families and additional 8.57 crore state specific schemes families - covering more than 80 crore 
beneficiaries. The scheme offers comprehensive coverage for a broad spectrum of secondary and tertiary
```

**Answer the model produced:**

```
1. The core AB PM‑JAY scheme is financed through public funds provided by the Union Government.
2. State‑specific schemes contribute additional financing, covering families under state‑funded components.
3. In Odisha’s converged scheme, the Union Government supports 67.8 lakh families while the state funds the remaining beneficiaries.
4. The Ayushman Vay Vandana senior‑citizen extension is a publicly funded initiative approved by the Union Cabinet.
5. Overall, the scheme operates on a joint Union‑state public‑funding model.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "How is the scheme funded?"

---

## Item 18  ·  `B_baseline_exp`

**Question:** How many days of pre-hospitalization are covered?

**Context the model was given:**

```
B.  Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) 
• Designed to create demand-driven healthcare reforms that meet immediate hospitalisation needs 
of the eligible beneficiary population 
• Provides cashless healthcare coverage to eligible beneficiaries, thereby protecting them from 
catastrophic health expenditure
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana is the world’s largest publicly-funded health 
insurance scheme,
15.14 crore eligible PM-JAY 
 providing financial protection for hospitalisation to over 
families and additional 8.57 crore state specific schemes families - covering more than 80 crore 
beneficiaries. The scheme offers comprehensive coverage for a broad spectrum of secondary and tertiary

6
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana 
(AB PM-JAY) is a flagship health assurance scheme of 
the Government of India aimed at providing financial 
protection against catastrophic health expenditures 
to economically vulnerable families. It offers health 
cover of up to ₹5 lakh per family per year for 
secondary and tertiary hospitalization, covering 
a wide range of medical and surgical procedures 
through a large network of empanelled public and 
private hospitals across the country. By adopting a 
cashless and paperless service model and focusing on 
inclusivity, AB PM-JAY seeks to reduce out-of-pocket 
expenses, improve access to quality healthcare, and 
strengthen India’s progress towards universal health 
coverage.
AB PM-JAY

of frontline workers such as 
, Anganwadi Workers (AWWs), and 
Accredited Social Health Activist (ASHAs)
Anganwadi Helpers (AWHs) into PMJAY. In October 2024, the Union Cabinet approved expansion of 
Ayushman Bharat PM JAY to include all citizens aged 70 years and above, irrespective of income or 
o-
soci
economic status. This initiative benefits approximately 4.5 crore families (approx. 6 crore senior citizens) 
by providing up to 
5 lakh per year in health coverage, distinct from family coverage.
Rs. 
Map. 2.7.1 Implementation Modes across States
Fig 2.7.2 Expansion of Beneϔiciary Base
5.24
8.57
8.68
10.01
10.75
2.6
0.34
FLW Families
70+ Families
Addtl Families
SECC Families
34.92
40.15
42.48
19.59
33.24
3.62
1.35
SECC Ben
Addtl Ben
70+ Ben
FLW's Ben
Additional
Beneϐiciaries
SECC

9
Over the past decade, India has witnessed significant reforms in the healthcare financing 
landscape, marked by the introduction and expansion of several state and centrally 
sponsored health insurance schemes aimed at improving access to quality healthcare. 
In line with India’s commitment towards Universal Health Coverage (UHC) and the 
Sustainable Development Goals. The Ayushman Bharat Pradhan Mantri Jan Arogya 
Yojana (AB PM-JAY) was launched in September 2018 as a flagship health assurance 
initiative of the Government of India.
AB PM-JAY is an entitlement-based scheme that provides financial protection against 
catastrophic health expenditure by offering an annual health cover of ₹5 lakh per family
```

**Answer the model produced:**

```
Not available in documents.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "How many days of pre-hospitalization are covered?"

---

## Item 19  ·  `B_baseline_exp`

**Question:** Is Aadhaar mandatory for PM-JAY?

**Context the model was given:**

```
implementation of AB PM-JAY in the state, SHA is also responsible for data sharing, verification and 
validation of family members, IEC, monitoring of the scheme etc. 
1.3.1 
Entitled Beneficiaries 
The objective of AB PM-JAY is to reduce catastrophic health expenditure, improve access to quality 
health care, reduce unmet needs and reduce out of pocket healthcare expenditures of poor and 
vulnerable families falling under the deprivation criteria of D1, D2, D3, D4, D5 and D7, automatically 
included category and broadly 11 defined occupational un-organized workers (in Urban Sector) of 
the Socio-Economic Caste Census (SECC) 2011 database of the State/ UT along with the estimated 
existing RSBY Beneficiary Families not figuring in the SECC Database. These eligible AB PM-JAY

of frontline workers such as 
, Anganwadi Workers (AWWs), and 
Accredited Social Health Activist (ASHAs)
Anganwadi Helpers (AWHs) into PMJAY. In October 2024, the Union Cabinet approved expansion of 
Ayushman Bharat PM JAY to include all citizens aged 70 years and above, irrespective of income or 
o-
soci
economic status. This initiative benefits approximately 4.5 crore families (approx. 6 crore senior citizens) 
by providing up to 
5 lakh per year in health coverage, distinct from family coverage.
Rs. 
Map. 2.7.1 Implementation Modes across States
Fig 2.7.2 Expansion of Beneϔiciary Base
5.24
8.57
8.68
10.01
10.75
2.6
0.34
FLW Families
70+ Families
Addtl Families
SECC Families
34.92
40.15
42.48
19.59
33.24
3.62
1.35
SECC Ben
Addtl Ben
70+ Ben
FLW's Ben
Additional
Beneϐiciaries
SECC

• The data must be Aadhaar-seeded to ensure robust identification and verification.
• District-level parity must be maintained to ensure equitable distribution of coverage.
• Comprehensive de-duplication at both family and individual levels must be undertaken to avoid 
overlaps.
A.  Beneficiary Base
Fig. 2.8.A.1 Expansion of Beneϔiciary Base under AB PM-JAY
10.74 Cr. Families
Originally, as per cabinet 
note 10.74 Cr. 
households identiϐied 
from SECC-2011 
database 
2018
Only Aadhaar Seeded
Moving away from non-
Aadhaar seeded SECC-2011 
database to only Aadhaar 
seeded databases 
(Antyodaya, BoCW, Ujjawala 
Ration Card, etc.) 
2021
12 Cr. Families
Beneϐiciary base increased to 
12 Cr. families based on 
decadal growth of 11.7% that 
makes approx 45 Cr. 
individuals eligible for the

PM-JAY and other welfare programs, ensuring inclusivity 
AB 
and equity in access to healthcare including organisation of Ayushman Sabhas and Ayushman Melas.
Ÿ
Ayushman Sabhas: Localised gatherings where beneficiaries are made aware about the benefits of 
AB PM-JAY and the enrolment process.
Ÿ
Ayushman Melas: Community events offering on-the-spot Ayushman card creation, health check-
ups, and awareness drives.
A cornerstone of the VBSY initiative is to ensure that every eligible family receives an Ayushman card a 
, 
gateway to cashless healthcare services. Key mechanisms include:
Ÿ
On-the-Spot Card Creation: Mobile units and booths set up during the Yatra facilitate instant e-
KYC and card printing.
Ÿ
```

**Answer the model produced:**

```
- The scheme requires beneficiary data to be Aadhaar‑seeded for robust identification and verification.  
- The transition is from non‑Aadhaar‑seeded SECC‑2011 records to exclusively Aadhaar‑seeded databases, indicating Aadhaar is mandatory for enrolment.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "Is Aadhaar mandatory for PM-JAY?"

---

## Item 20  ·  `B_baseline_exp`

**Question:** Is there a premium to be paid by the beneficiary?

**Context the model was given:**

```
B.  Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) 
• Designed to create demand-driven healthcare reforms that meet immediate hospitalisation needs 
of the eligible beneficiary population 
• Provides cashless healthcare coverage to eligible beneficiaries, thereby protecting them from 
catastrophic health expenditure
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana is the world’s largest publicly-funded health 
insurance scheme,
15.14 crore eligible PM-JAY 
 providing financial protection for hospitalisation to over 
families and additional 8.57 crore state specific schemes families - covering more than 80 crore 
beneficiaries. The scheme offers comprehensive coverage for a broad spectrum of secondary and tertiary

2.5  Funding of the Scheme
AB PM-JAY is a centrally-sponsored scheme, with costs shared between the Central and State 
governments. The Government of India defines a national ceiling for the amount payable per family, 
setting the maximum limit for Centre’s contribution to the overall expenditure. 
Premium Determination
In states implementing the scheme in ‘Insurance’ mode, the premium is determined through an open 
tendering process, conducted each time the contract period of the insurance agency expires. For the states 
implementing in ‘Trust’ mode, the Government of India has set a maximum ceiling for the estimated 
annual premium. As of now, this amount is fixed at Rs. 1052 per family annually. An additional Rs. 50 per

annual premium. As of now, this amount is fixed at Rs. 1052 per family annually. An additional Rs. 50 per 
family annually is allocated to cover administrative expenses, which are also shared between the Centre 
and the state/UTs in the same proportion as the premium.
Premium Sharing & Administrative Expenses
The premium is shared between the Central government and states/UTs based on the directives issued by 
the Ministry of Finance as given in figure below. 
Financing of the Scheme
AB PM-JAY is a centrally sponsored scheme. The costs are shared between Central and
state governments in the following ratio: 
60:40 Ratio
States
 (other than North-Eastern states & three Himalayan states
) and Union
/UTs
/UTs
 
Territories with legislature
90:10 Ratio

No copayment and Trust Mode
All residents (≥5 years), Coverage Rs. 5 lakh
for PM-JAY Rs. 2.5 lakh (2–3 members),
Rs. 4 lakh (≥4 members) with Trust Model
All Population, Coverage Rs. 5 lakh,
no co-payment, Trust Mode
All except CGHS/ECHS/ESIC; PMJAY, AAUY, SGHS groups,
Coverage Rs. 5 lakh (PMJAY/AAUY), No upper limit (SGHS),
No co-payment, Trust Mode
Indigenous/permanent resident and Govt
& pensioners, Coverage Rs. 5 lakh
(general), Rs. 20 lakh (Govt/pensioners)
All citizens except Government employees.
Cover up to Rs 5,30,000 per family,
With Co-payment, Insurance Mode.
All Population, Coverage Rs. 5 lakh,
no co-payment, Trust Mode
Eligibility
1. BPL (Antyodaya
    & Priority RC)
2. APL cardholders
Coverage
BPL Rs. 5 Lakh
 APL Rs. 50,000/-
(Additional Top-up
up to Rs. 25 lakh)
```

**Answer the model produced:**

```
- Beneficiaries are not required to pay any premium; the scheme provides cashless coverage.  
- Premiums are funded by the Central and State/UT governments according to the prescribed sharing ratios.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "Is there a premium to be paid by the beneficiary?"

---

## Item 21  ·  `B_baseline_exp`

**Question:** What anti-fraud measures are in place under PM-JAY?

**Context the model was given:**

```
61
Outcome
The intervention verified 276 private hospitals (44%) across all divisions, 
imposed penalties of ₹5.58 crore (₹1.39 crore recovered), de-empanelled 3 
hospitals, and suspended specific specialties in 27 hospitals. It significantly 
enhanced compliance, transparency, and fraud prevention under AB PM-
JAY. Sustainability was ensured by using existing manpower, IT systems, and 
infrastructure, with regular CEO led review meetings and automation tools.
6.1 Daksh Ayushman: Multi Layered Anti Fraud Model 
6.2 Cross-District Flying Squads for Fraud Detection
Madhya Pradesh
Haryana
Madhya Pradesh saw a rise in suspicious and irregular claims under Ayushman Bharat – Niramayam, including

impersonation, counterfeiting, misappropriation, criminal breach of trust, cheating, forgery, falsification, 
and concealment etc.
Abuse/Fraud can be committed by any stakeholder/entity involved in the implementation of AB PM-JAY, 
with or without collusion of others like beneficiaries, healthcare providers, village-level executives 
(VLE)/Pradhan Mantri Arogya Mitras (PMAM), staff of insurance companies, Third Party Administrators, 
Implementation Support Agencies, or NHA/SHA functionaries, including their contracted parties.
Over the years, NHA has developed a comprehensive set of guidelines, manuals and SOPs to facilitate 
implementation of anti-fraud measures by states, including detection of entities and stakeholders

6.2 Cross-District Flying Squads for Fraud Detection
Madhya Pradesh
Haryana
Madhya Pradesh saw a rise in suspicious and irregular claims under Ayushman Bharat – Niramayam, including 
inflated billing, avoidable admissions, incomplete documentation, and non compliance with statutory norms. 
Existing monitoring systems were not able to detect these complex, recurring fraud patterns, leading to 
financial loss and poorer service quality.
To strengthen fraud prevention, the state launched Daksh Ayushman, a multi layered, data driven anti 
fraud model integrating national alerts, state analytics, and field verification. It combined insights from 
NAFU triggers, BIS checks and TMS based red flags to identify high risk hospitals.  HEM based hospital audits

64
Chhattisgarh faced a high number of fraud triggers and suspicious claims, along with weak monitoring systems, 
and limited awareness among field officials and empanelled hospitals. 
	
The State Anti-Fraud Unit (SAFU) was strengthened by deployment of MBBS doctors and through creation 
of Standard Operating Procedures (SOPs) for standardized audits. Multi tier monitoring and accountability 
frameworks involving DIUs, EHCP and SAFU Doctors were established. 
Large scale reinspection of almost every empanelled hospital in the state was carried out. The state also 
shifted towards a proactive model of prevention, detection, and correction, supported by regular interactions 
with EHCPs to build assurance and improve compliance.
```

**Answer the model produced:**

```
- Verified 276 private hospitals, imposed ₹5.58 crore in penalties (₹1.39 crore recovered), de‑empanelled 3 hospitals and suspended specific specialties in 27 hospitals to enforce compliance.  
- Implemented the Daksh Ayushman multi‑layered, data‑driven anti‑fraud model that merges national alerts, state analytics, NAFU triggers, BIS checks, TMS red‑flags and field verification to identify high‑risk hospitals.  
- Deployed cross‑district flying squads and State Anti‑Fraud Units staffed with MBBS doctors, operating under SOP‑based audits and a multi‑tier monitoring framework (DIUs, EHCP, SAFU doctors) for large‑scale re‑inspection of empanelled facilities.  
- Leveraged existing manpower, IT infrastructure, automation tools and regular CEO‑led review meetings to sustain transparency, monitoring and fraud prevention.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What anti-fraud measures are in place under PM-JAY?"

---

## Item 22  ·  `B_baseline_exp`

**Question:** What challenges do hospitals face processing claims through TMS?

**Context the model was given:**

```
2. Excess-payment to EHCP:  
In case of excess payment to the hospital in a settled claim, a recovery can be initiated by 
ACO through TMS for the excess amount. 
3. Wrong claim payment to EHCP:  
 
17 Draft Contract Agreement for Selection of Insurance Company for the implementation of Ayushman Bharat – PM-JAY: Section 14.2  
18 Grievance redressal guidelines  - https://pmjay.gov.in/sites/default/files/2020-03/Revised%20Grievance%20Redressal-
February%202020.pdf 
19  Grievance 
redressal 
guidelines 
 
- 
https://pmjay.gov.in/sites/default/files/2020-03/Revised%20Grievance%20Redressal-
February%202020.pdf

the Empanelled Health Care Provider submits the proper and relevant Claim documents that 
substantiates their right to re-open such claims. 
5.1.13 Grievance redressal : 
 
Grievance redressal mechanism under PMJAY ensures that grievances of all stakeholders including 
EHCPs are redressed in the prescribed mechanism and within time frame as mentioned in the 
Grievance Redressal Guidelines19.  
A robust, bi-lingual, user-friendly web-based grievance redressal system enables a person to 
register grievance on the portal https://grievance.pmjay.gov.in or https://cgrms.pmjay.gov.in/ or on 
PM-JAY mobile application. 
5.1.14 Erroneous Claims  
( Partial Payment/ Excess Payment/ Recovery amount) 
Erroneous Claim – are claims where the claim amount is settled is either less or more than the

audit.  
 
B. Medical Cases - Payment for 100% of the daily package rate for the full number of days for which 
the patient was admitted will be paid as per the category of ward. Required documentation (clinical 
notes) for each full day will need to be submitted for payment to be considered. 
 
3. Patient Referred to another hospital 
It is important to note that an empanelled hospital should refer the patients only to another empanelled 
hospital and only in exceptional circumstances referral to non-empanelled hospital shall be done. Strong 
justification will need to be provided by the hospital for referring the patient to a non-empanelled hospital. 
 
As per PM-JAY policy, treatment package includes complications arising out of surgery. However in

Partial Payment Guidelines 
Introduction 
Once a patient is admitted under Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (PM-JAY) in an 
empanelled hospital, in normal course the patient will be discharged by the hospital after completing the 
treatment. Hence in majority of cases, the payment to the hospital will be done based on the package booked 
and rates prescribed for that package. 
However, in some cases, this may not happen due to various reasons e.g. patient may leave against medical 
advice, patient may die within the hospital or patient may need to be referred to another hospital. In these 
special cases clarity needs to be provided to both hospitals and the payers (State Health Agency/ Insurance 
Company) regarding payments to the hospitals.
```

**Answer the model produced:**

```
1. Detecting that a claim has been settled for more than the audited amount and initiating recovery of the excess through the ACO’s TMS function.
2. Providing the complete and relevant claim documents required to justify reopening a claim within the TMS workflow.
3. Correcting erroneous claims—whether partially paid, over‑paid, or requiring recovery—by navigating the TMS’s error‑handling procedures.
4. Addressing grievances related to TMS claim processing through the prescribed bilingual web portal and meeting the stipulated resolution timelines.
5. Supplying daily clinical notes for each admitted day to substantiate the package rate, preventing payment disputes that may be flagged in TMS.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What challenges do hospitals face processing claims through TMS?"

---

## Item 23  ·  `B_baseline_exp`

**Question:** What documents are needed for PM-JAY beneficiary identification?

**Context the model was given:**

```
G. Training of EHCP staff and Ayushman Mitras by the SHA/  Insurer. 
The State shall ensure availability of above, in order to carry out all the activities laid down 
in this guideline.  
1.3. Process for Beneficiary identification, issuance of PMRSSM e-card and transaction 
for service delivery 
 
Responsibility of – Ayushman Mitra or another authorised person at EHCP 
Timeline – Ongoing 
A. Beneficiary Verification & Authentication  
i) Member may bring the following to the PMRSSM helpdesk: 
- Letter from MoHFW/NHA 
- RSBY Card 
- Any other defined document as prescribed by the State Government 
ii) Ayushman Mitra/Operator will check if PMRSSM e-Card/ PMRSSM ID/ 
Aadhaar Number is available with the beneficiary  
iii) In case Internet connectivity is available at hospital 
-

Aadhaar Card/Number/ Ration Card for verification (in absence of 
Aadhaar) 
- 
Beneficiary mobile number will be captured. 
- 
If Aadhaar Card/Number is available and authenticated online then 
patient will be verified under scheme and will be issued a PMRSSM e-Card 
for getting the cashless treatment. 
- 
Beneficiary gender and year of birth will be captured with Aadhaar eKYC 
or Ration Card 
- 
If Aadhaar Card/Number is not available then beneficiary will advised to 
get the Aadhaar Card/number within stipulated time.

the Socio-Economic Caste Census (SECC) 2011 database of the State/ UT along with the estimated 
existing RSBY Beneficiary Families not figuring in the SECC Database. These eligible AB PM-JAY 
beneficiary families are provided coverage for secondary, tertiary and day care procedures (as 
applicable) for treatment of diseases and medical conditions through a network of Empanelled Health 
Care Providers (EHCP) anywhere in India.  
Unit of coverage under the Scheme is a family and each family for this Scheme is referred to as an 
AB PM-JAY Beneficiary Family Unit, which comprises all members in that family. Any addition in the 
family is allowed only as per the provisions approved by the Government. The presence of name in

generation.
Village wise beneficiary data was made available on the state portal with Excel export and print options. A 
detailed user manual in Telugu was circulated, and training on mobile app usage was conducted for district 
and mandal officers. Logins were created for all ANMs, and enumeration progress was tracked centrally.
Outcome
More than 80% of families across the state were successfully identified. The 104 
call center received 120–180 daily calls related to AB PM-JAY cards and scheme 
benefits. Awareness of the scheme increased significantly, with ANMs serving as 
accessible and trusted points of contact in the field.
```

**Answer the model produced:**

```
- Letter from MoHFW/NHA  
- RSBY Card  
- Aadhaar Card/Number (or Aadhaar eKYC)  
- Ration Card or any other document defined by the State Government
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What documents are needed for PM-JAY beneficiary identification?"

---

## Item 24  ·  `B_baseline_exp`

**Question:** What happens if a hospital charges extra money from a PM-JAY patient?

**Context the model was given:**

```
the Empanelled Health Care Provider submits the proper and relevant Claim documents that 
substantiates their right to re-open such claims. 
5.1.13 Grievance redressal : 
 
Grievance redressal mechanism under PMJAY ensures that grievances of all stakeholders including 
EHCPs are redressed in the prescribed mechanism and within time frame as mentioned in the 
Grievance Redressal Guidelines19.  
A robust, bi-lingual, user-friendly web-based grievance redressal system enables a person to 
register grievance on the portal https://grievance.pmjay.gov.in or https://cgrms.pmjay.gov.in/ or on 
PM-JAY mobile application. 
5.1.14 Erroneous Claims  
( Partial Payment/ Excess Payment/ Recovery amount) 
Erroneous Claim – are claims where the claim amount is settled is either less or more than the

2. Excess-payment to EHCP:  
In case of excess payment to the hospital in a settled claim, a recovery can be initiated by 
ACO through TMS for the excess amount. 
3. Wrong claim payment to EHCP:  
 
17 Draft Contract Agreement for Selection of Insurance Company for the implementation of Ayushman Bharat – PM-JAY: Section 14.2  
18 Grievance redressal guidelines  - https://pmjay.gov.in/sites/default/files/2020-03/Revised%20Grievance%20Redressal-
February%202020.pdf 
19  Grievance 
redressal 
guidelines 
 
- 
https://pmjay.gov.in/sites/default/files/2020-03/Revised%20Grievance%20Redressal-
February%202020.pdf

audit.  
 
B. Medical Cases - Payment for 100% of the daily package rate for the full number of days for which 
the patient was admitted will be paid as per the category of ward. Required documentation (clinical 
notes) for each full day will need to be submitted for payment to be considered. 
 
3. Patient Referred to another hospital 
It is important to note that an empanelled hospital should refer the patients only to another empanelled 
hospital and only in exceptional circumstances referral to non-empanelled hospital shall be done. Strong 
justification will need to be provided by the hospital for referring the patient to a non-empanelled hospital. 
 
As per PM-JAY policy, treatment package includes complications arising out of surgery. However in

NHA is committed to delivering quality essential healthcare while ensuring that beneficiaries and 
healthcare providers are empowered to actively participate in the implementation of AB PM-JAY. A critical 
element of this empowerment process is the grievance redressal mechanism, underpinned by a National 
Call Centre established at the Centre to provide immediate and efficient support to all stakeholders.
The objective of the grievance redressal under AB PM-JAY is to ensure that grievances of all stakeholders 
are redressed within the time frame as mentioned in the Grievance Guidelines, upto the satisfaction of the 
aggrieved party based on the principles of natural justice while ensuring cashless access to timely and 
quality healthcare remains uncompromised.
   I.  GRIEVANCE REDRESSAL
```

**Answer the model produced:**

```
- If a hospital receives an excess payment in a settled claim, the amount is treated as an erroneous claim.  
- The ACO can initiate recovery of the excess amount through the TMS system.  
- The hospital (or any stakeholder) may lodge a grievance about the over‑charge via the PM‑JAY web portal, CGRMS portal, or mobile app, which will be addressed per the Grievance Redressal Guidelines.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What happens if a hospital charges extra money from a PM-JAY patient?"

---

## Item 25  ·  `B_baseline_exp`

**Question:** What happens if a treatment requires multiple packages?

**Context the model was given:**

```
PM-JAY, an additional shared top-up cover upto 
5 lakh per year will be available. 
Rs. 
• For the senior citizens of the age of 70 years and above in the families which are not covered at 
present under AB PM JAY or any other government funded health insurance scheme, a shared cover 
-
up to Rs  5 lakh per year will be available. This cover will not be available to the other members (who 
.
are not of the age 70 years and above) of these new families. 
• To ensure that beneficiaries claim benefits under only one scheme, senior citizens aged 70 years and 
above who are covered under various schemes such as CGHS, ECHS, and Ayushman CAPF, with 
similar provisions available under State/UT healthcare schemes would be required to opt for any

packages. 
3. AB PM-JAY is a cashless scheme, where no beneficiary should be made to pay for availing 
treatment in any AB PM-JAY empanelled hospitals. However, upon exhaustion of the beneficiary 
AB PM-JAY wallet of Rs. 5.00 Lakhs, or if the treatment cost exceeds the benefit coverage 
amount available with the beneficiary wallet then the liability for such remaining treatment cost 
as per the package rates defined in the HBP list will be borne by the beneficiary. Beneficiary 
should be communicated in advance about the additional payment before the start of treatment.  
4. In case an AB PM-JAY beneficiary is required to undertake multiple surgical procedures in one 
OT session, then the procedure with highest rate shall be considered as the primary package

expanding coverage upto Rs.25 lakh per lakh. The scheme includes 45 benefit packages covering kidney, 
liver, heart, lung, and bone marrow transplants, as well as cochlear implants. Key innovations under this 
initiative include coverage of high-cost solid organ transplants beyond the national PM-JAY package, provision 
of treatment outside the state on a reimbursement basis and inclusion of air travel and cost for one 
attendant for out of state treatment. Financially, the programme is fully state-funded under the MAA Yojana. 
While the services are provided by the empanelled hospitals, both public and private, for portability cases, no 
objection certificate is issued by the medical college hospitals.
Outcome
Between April 2022 and July 2024, claims amounting to ₹61.47 crore were

9
Over the past decade, India has witnessed significant reforms in the healthcare financing 
landscape, marked by the introduction and expansion of several state and centrally 
sponsored health insurance schemes aimed at improving access to quality healthcare. 
In line with India’s commitment towards Universal Health Coverage (UHC) and the 
Sustainable Development Goals. The Ayushman Bharat Pradhan Mantri Jan Arogya 
Yojana (AB PM-JAY) was launched in September 2018 as a flagship health assurance 
initiative of the Government of India.
AB PM-JAY is an entitlement-based scheme that provides financial protection against 
catastrophic health expenditure by offering an annual health cover of ₹5 lakh per family
```

**Answer the model produced:**

```
- If several surgical procedures are performed in a single OT session, the procedure with the highest rate is treated as the primary package.  
- The claim is settled on the basis of that primary package, with coverage extended up to Rs 25 lakh for the case.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What happens if a treatment requires multiple packages?"

---

## Item 26  ·  `B_baseline_exp`

**Question:** What is a Medical Audit?

**Context the model was given:**

```
Guidelines for Utilisation of Claim Revenues by Government Hospitals Under Ayushman Bharat PM-JAY
18
Audits
16.1	 Each government hospital shall ensure annual statutory audits of PM-JAY claim funds 
at the disposal of the government hospitals.
16.2	 Annual statutory audits of the SHA shall include a separate schedule showing audited 
receipt and expenditure statement for the funds transacted through the bank account 
referred to in Para 13.1(b).
16.3	 Such audits shall be completed and report available within 180 days of the end of the 
financial year.
16.4	 SHAs may consider including audit of PM-JAY claim revenue funds within the scope 
of existing concurrent/internal auditors and statutory auditors of NHM or set up 
mechanisms for hiring separate auditors.

audit.  
 
B. Medical Cases - Payment for 100% of the daily package rate for the full number of days for which 
the patient was admitted will be paid as per the category of ward. Required documentation (clinical 
notes) for each full day will need to be submitted for payment to be considered. 
 
3. Patient Referred to another hospital 
It is important to note that an empanelled hospital should refer the patients only to another empanelled 
hospital and only in exceptional circumstances referral to non-empanelled hospital shall be done. Strong 
justification will need to be provided by the hospital for referring the patient to a non-empanelled hospital. 
 
As per PM-JAY policy, treatment package includes complications arising out of surgery. However in

facility ensuring appropriate quality of care. At the time of audit, if AB PM-JAY beneficiaries are 
admitted in the hospital, then the auditor conducts live audits to establish the correctness of 
information recorded in the documents, necessity of treatment and obtain any feedback of the patient 
regarding the quality of service, and whether all benefits of the scheme were made available to 
her/him. 
Beneficiary Medical audit 
In case the patient has already been discharged and as need be, the medical auditor may visit 
beneficiary’s home to revalidate/corroborate the information/case papers etc. collected from the 
hospital and the procedure blocked/claim submitted 
 
Figure Investigations 2 Field Audit Flow

Guidelines for Utilisation of Claim Revenues by Government Hospitals Under Ayushman Bharat PM-JAY
11
b.	
Medical and surgical supplies as needed for the treatment of PM-JAY patients.
c.	
Payments for pathology tests and radiology investigations (x-ray, ultrasound, CT 
scan, etc.) for PM-JAY patients if such tests/investigations are not available within 
the government hospital and therefore are done from outside the concerned 
government hospital (this could be at another government hospital which has such 
facilities or from a nearby private provider). In all such cases, rates at which such 
services can be procured from other government hospitals and private providers 
should ideally be equal to or less than CGHS rates for such tests/investigations 
applicable for that city. 
d.
```

**Answer the model produced:**

```
- A medical audit entails an auditor examining a beneficiary’s case during admission (live audit) to confirm the correctness of recorded information, the necessity of the treatment, and the quality of service provided.  
- The auditor may also, after discharge, visit the beneficiary’s home to re‑validate or corroborate the case documents and the associated claim details, ensuring all scheme benefits were made available.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What is a Medical Audit?"

---

## Item 27  ·  `B_baseline_exp`

**Question:** What is the Transaction Management System (TMS)?

**Context the model was given:**

```
1.5 IMPLEMENTATION  
Various States are using different models for implementing PM-JAY 
They can implement scheme through 
1. Assurance/trust model  
2. Insurance model  
3. Mixed model  
In case State Govt chooses to implement through mixed model, it can further choose as to what 
amount shall be borne by Trust and what amount shall be underwritten by Insurance Company.  
About AB PM-JAY Coverage, Implementation, Hospital empanelment, Packages and rates please 
refer to PM-JAY website. 
2 PURPOSE OF CLAIMS ADJUDICATION MANUAL 
The purpose of Claims Adjudication Manual is  
• 
To build capacities of adjudication team for accurate and timebound processing / settlement 
of claims under AB PM-JAY.  
• 
Enhance the skills for combining fundamental concepts, system capabilities and human

– covered person, medical condition – symptoms, diagnosis, treatment, policy exclusions, period, 
available sum insured, pre-agreed tariff/package rate, empaneled hospital etc.   
In PMJAY, claim adjudication is done through integrated workflows between three key systems – 
Beneficiary Identification System (BIS), Transaction Management System (TMS) and Hospital 
Empanelment Module (HEM). The key tasks are performed under Transaction Management 
System(TMS), partially at the time of Pre-authorization by Pre-authorization Processing Doctor 
(PPD) and later at the time of final claim settlement by Claim Processing Doctor (CPD) based on the 
documents received from hospital.     
While approving a Pre-auth request or adjudicating a claim at the settlement stage, the processing

AB PM-JAY 2.0 - Key Applications 
Beneficiary Identification
System (BIS) 
Hospital Empanelment
Management (HEM) 
Transaction Management
System- Provider
(TMS-provider) 
Central Grievance Redressal
Management System (CGRMS) 
SAMVAAD
Learning Management
System (LMS) 
IT Helpdesk
As a completely paperless scheme, AB PM-JAY relies heavily on a robust IT backbone to ensure seamless 
implementation. 
Core IT Applications for AB PM-JAY implementation include: 
A. User Management Portal (UMP)
B. Beneficiary Identification System (BIS)
C. National Health Claims Exchange (NHCX)
D. Transaction Management System – Provider
E. Transaction Management System – Payer
F. Hospital Empanelment Module (HEM)
J.  Information Technology

Guidelines for Pradhan Mantri Rashtriya Swasthya Suraksha Mission (PMRSSM) 
1. Guidelines on Claim Settlement  
 
All Empanelled Health Care Providers (EHCP) will make use of IT system of PMRSSM to 
manage the claims related transactions. IT system of PMRSSM has been developed for 
online transactions and all stakeholders are advised to maintain online transactions 
preferably to ensure the claim reporting in real time. However, keeping in mind the 
connectivity constraints faced by some districts an offline arrangement has also been 
included in the IT system that has to be used only when absolute. The PMRSSM strives to 
make the entire claim management paperless that is at any stage of claim registration,
```

**Answer the model produced:**

```
- An IT application that handles claim‑related transactions, supporting both pre‑authorization processing by the Pre‑authorization Processing Doctor and final settlement by the Claim Processing Doctor.  
- Integrated with the Beneficiary Identification System and Hospital Empanelment Module to enable end‑to‑end, paperless claim adjudication.  
- Exists in two variants—Provider (TMS‑provider) and Payer (TMS‑payer)—to manage transactions from the hospital side and the insurer/payor side respectively.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What is the Transaction Management System (TMS)?"

---

## Item 28  ·  `B_baseline_exp`

**Question:** What is the claim settlement process for hospitals?

**Context the model was given:**

```
audit.  
 
B. Medical Cases - Payment for 100% of the daily package rate for the full number of days for which 
the patient was admitted will be paid as per the category of ward. Required documentation (clinical 
notes) for each full day will need to be submitted for payment to be considered. 
 
3. Patient Referred to another hospital 
It is important to note that an empanelled hospital should refer the patients only to another empanelled 
hospital and only in exceptional circumstances referral to non-empanelled hospital shall be done. Strong 
justification will need to be provided by the hospital for referring the patient to a non-empanelled hospital. 
 
As per PM-JAY policy, treatment package includes complications arising out of surgery. However in

the Empanelled Health Care Provider submits the proper and relevant Claim documents that 
substantiates their right to re-open such claims. 
5.1.13 Grievance redressal : 
 
Grievance redressal mechanism under PMJAY ensures that grievances of all stakeholders including 
EHCPs are redressed in the prescribed mechanism and within time frame as mentioned in the 
Grievance Redressal Guidelines19.  
A robust, bi-lingual, user-friendly web-based grievance redressal system enables a person to 
register grievance on the portal https://grievance.pmjay.gov.in or https://cgrms.pmjay.gov.in/ or on 
PM-JAY mobile application. 
5.1.14 Erroneous Claims  
( Partial Payment/ Excess Payment/ Recovery amount) 
Erroneous Claim – are claims where the claim amount is settled is either less or more than the

2. Excess-payment to EHCP:  
In case of excess payment to the hospital in a settled claim, a recovery can be initiated by 
ACO through TMS for the excess amount. 
3. Wrong claim payment to EHCP:  
 
17 Draft Contract Agreement for Selection of Insurance Company for the implementation of Ayushman Bharat – PM-JAY: Section 14.2  
18 Grievance redressal guidelines  - https://pmjay.gov.in/sites/default/files/2020-03/Revised%20Grievance%20Redressal-
February%202020.pdf 
19  Grievance 
redressal 
guidelines 
 
- 
https://pmjay.gov.in/sites/default/files/2020-03/Revised%20Grievance%20Redressal-
February%202020.pdf

1.5 IMPLEMENTATION  
Various States are using different models for implementing PM-JAY 
They can implement scheme through 
1. Assurance/trust model  
2. Insurance model  
3. Mixed model  
In case State Govt chooses to implement through mixed model, it can further choose as to what 
amount shall be borne by Trust and what amount shall be underwritten by Insurance Company.  
About AB PM-JAY Coverage, Implementation, Hospital empanelment, Packages and rates please 
refer to PM-JAY website. 
2 PURPOSE OF CLAIMS ADJUDICATION MANUAL 
The purpose of Claims Adjudication Manual is  
• 
To build capacities of adjudication team for accurate and timebound processing / settlement 
of claims under AB PM-JAY.  
• 
Enhance the skills for combining fundamental concepts, system capabilities and human
```

**Answer the model produced:**

```
1. Prepare the claim for the full daily package rate for each day of admission and attach the clinical notes for every full day.
2. If the patient was referred, include documentation that the referral was to an empanelled hospital; for non‑empanelled referrals, provide a strong justification.
3. Submit the claim and all supporting documents through the PM‑JAY portal/TMS for adjudication by the ACO.
4. The ACO reviews the claim; if it is identified as erroneous (partial, excess, or wrong payment), it may recover excess amounts via TMS or allow the hospital to re‑open the claim with additional evidence (e.g., surgery complications).
5. If settlement issues persist, the hospital can register a grievance on the bilingual web‑based grievance portal or mobile app for resolution within the prescribed timeframe.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What is the claim settlement process for hospitals?"

---

## Item 29  ·  `B_baseline_exp`

**Question:** What is the role of the District Implementation Unit (DIU)?

**Context the model was given:**

```
Ÿ Capacity building of stakeholders and collecting feedback for improvements
   C.  District Implementation Unit
At the district level, District Implementation Units
 play a critical role in the execution of the scheme. 
 (DIUs)
As per the revised DIU guidelines issued on April, 2023, the DIUs function under the guidance of an  
Executive Council chaired by the  District Collector, with  the Hon’ble Member of Parliament as the patron, 
the Hon’ble MLA as member, and the Chief Medical Officer (CMO) as Member Secretary. 
The 
 of the operational set-up of the DIU. The 
Chief Medical Officer shall be the administrative head
operational team includes: 
Ÿ District Programme Co-ordinator (DPC): Focuses on awareness generation, beneficiary 
identification, and hospital engagement

operational team includes: 
Ÿ District Programme Co-ordinator (DPC): Focuses on awareness generation, beneficiary 
identification, and hospital engagement
Ÿ District Operations Manager (DOM): Handles grievance redressal, fraud control, and capacity 
building
Ÿ District Information System Manager (DISM): Manages technology readiness, monitoring and 
reporting.
Key Functions of DIUs include: 
Ÿ Support in conducting awareness campaigns for beneficiaries
Ÿ Facilitating creation of Ayushman cards
Ÿ Supporting hospital empanelment and fostering effective engagement with them
Ÿ Handling beneficiary and hospital grievances 
Ÿ Capacity building of stakeholders, including Pradhan Mantri Arogya Mitras, frontline health 
workers, and card creation agencies

beneficiaries, particularly in remote and underserved areas, to ensure equitable access to healthcare 
benefits under the scheme.
Fully functional DIUs are vital to last-mile implementation of the scheme. These units will be further 
strengthened and empowered to support Ayushman card saturation drives, coordinate with empanelled 
hospitals, and serve as a crucial link between SHAs and beneficiaries to ensure smooth service delivery at 
the district level.
Seamless, user-friendly, and efficient IT infrastructure is the backbone of AB PM-JAY. Continuous upgrades 
and optimization of core digital platforms, such as the BIS, TMS, HEM, and CGRMS will be undertaken to 
improve accessibility and operational efficiency for all stakeholders.

Ÿ Addressing queries from Constitutional and statutory institutions like the CAG, National Human 
Rights Commission, Central Bureau of Health Intelligence, etc.
Ÿ Reviewing monthly reports submitted to NITI Aayog;  briefing the MoHFW, and
Ÿ Drafting responses  during Parliamentary Sessions (PQ) and departmental standing committees 
C.  Strategy and Policy Making
Ÿ Development of State Action Plans in collaboration with SHAs, and other NHA divisions, such as 
Operations, Hospital Network & Quality Assurance, and Finance
Ÿ Drafting policy briefs for key stakeholders like the Department of Expenditure, MoHFW etc.
Ÿ Developing strategic interventions to boost beneficiary identification, scheme utilization, and 
hospital empanelment under AB PM-JAY
```

**Answer the model produced:**

```
- Executes scheme activities at district level under an Executive Council chaired by the District Collector, with the CMO as administrative head.  
- Conducts beneficiary awareness campaigns, facilitates Ayushman card creation, and supports hospital empanelment and engagement.  
- Handles beneficiary and hospital grievances, builds capacity of stakeholders (e.g., PM‑Arogya Mitras, frontline workers, card‑creation agencies), and coordinates with State Health Agencies for smooth service delivery.  
- Drives Ayushman card saturation initiatives and acts as the primary link between SHAs, empanelled hospitals, and beneficiaries.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "What is the role of the District Implementation Unit (DIU)?"

---

## Item 30  ·  `B_baseline_exp`

**Question:** Who is a State Nodal Agency (SNA)?

**Context the model was given:**

```
B.  Functions of NHA: ABDM
NHA leads the implementation of the Ayushman Bharat Digital Mission (ABDM) in co-ordination with 
various ministries/departments of the Government of India, state governments, private sector entities, 
and civil society organisations. Its key responsibilities include:
i. Providing administrative and technical leadership to ABDM
ii. Proposing policy direction to the Mission Steering Group, Empowered Committee, and MoHFW, 
as required
iii. Develop self-financing models for ABDM
iv. Implementing policies and decisions approved by the Mission Steering Group and Empowered 
Committee
v. Engaging stakeholders, including the private sector and civil society, to develop strategic 
partnerships to achieve ABDM’s objectives

2.3  Implementation Structure
Implementing a scheme as large as AB PM-JAY requires a robust, decentralized institutional framework. 
To this end, a three-tier structure has been established, comprising dedicated institutional bodies at the 
national, state, and district levels to oversee its execution across the country. 
   A.  National Health Authority
The National Health Authority serves as the apex body responsible for implementing India’s flagship 
heath assurance scheme. Headed by a full-time CEO who 
 full functional authority, NHA oversees the 
has
 
design, roll-out, implementation and management of the AB PM-JAY scheme across the country. 
NHA is guided by a Governing Board, which provides policy-level stewardship and direction.
Key functions of NHA

AB PM-JAY was held on July 22, 2024, for nominated state officials from 
across India. A total of 26 officials attended the portal demonstration.
 
  Participation By NHA in Various Events
Throughout the year, NHA actively participated in numerous events, using these outreach efforts to engage 
with the target population, address their queries, and promote the features and benefits of the scheme. 
The AB PM-JAY and ABDM stalls at these events were well-branded and the creatives designed to clearly 
communicate the scheme features
leaflets, flyers, pocket brochures, pamphlets, etc.
 through 
202
Annual Report 2024-25

Health Agency was reconstituted as the National Health Authority on 2nd January 2019, under 
Gazette Notification Registered No. DL –(N) 04/0007/2003-18. 
1.3 STATE HEALTH AGENCIES 
SHA is a nodal agency responsible for implementation of AB PM-JAY in the State/UT is headed by 
CEO. SHA can hire required additional staff, engage Implementation Support Agency (ISA)/Insurer 
for implementation of the scheme. CEO, SHA is appointed by the State government and is ex-officio 
member secretary of the Governing Council of the SHA. Along with day to day operations of 
implementation of AB PM-JAY in the state, SHA is also responsible for data sharing, verification and 
validation of family members, IEC, monitoring of the scheme etc. 
1.3.1 
Entitled Beneficiaries
```

**Answer the model produced:**

```
- The State Nodal Agency is the State Health Agency (SHA) designated by each State/UT to implement AB PM‑JAY.  
- It is led by a CEO appointed by the State government, who also serves as ex‑officio member secretary of the SHA Governing Council.  
- The SHA can recruit additional staff and engage an Implementation Support Agency or insurer to carry out scheme activities.  
- Its responsibilities include day‑to‑day operation of AB PM‑JAY in the state, data sharing, verification and validation of family members, IEC activities, and monitoring of the scheme.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "B_baseline_exp" → "Who is a State Nodal Agency (SNA)?"

---

## Item 31  ·  `C_pipeline`

**Question:** Are food services provided to the patient?

**Context the model was given:**

```
2. Day care procedures 
3. Pre-hospitalization up to 3 days 
4. Medicine and medical consumables 
5. Non-intensive and intensive care services 
6. Medical implantation services (where necessary) 
8. Food services 
9. Post-hospitalization follow-up care up to 15 days 
 
Figure 2 AB PM-JAY Benefits 
1.4 HEALTH BENEFIT PACKAGE AND RATES 
For Hospitalization expenses, package rates shall include all the costs associated with the treatment 
like: 
1. Registration charges 
2. Bed charges DVOs are assigned random field visits through the mobile application to check the authenticity 
and quality of services provided by empanelled hospitals. The delivery of quality health care services through the empanelled EHCPs is one of the key objectives of 
AB PM-JAY. provided 
 
 
Rejection of claim and penalty 
upto 5 times the amount 
claimed for services not 
provided, to SHA 
Rejection of claim 
and penalty of 
upto10 times the 
amount claimed for 
services not 
provided, to SHA, 
suspension of 
hospital 
 
 
 
De-empanelment/ 
blacklisting 
 
 
 
 
Up coding/ 
Unbundling/ 
Unnecessary 
Procedures 
 
 
Rejection of claim and penalty 
of up to 10 times the excess 
amount claimed due to up 
coding/unbundling/ 
unnecessary procedures, to 
SHA 
SHA may decide the amount 
based on the severity of the 
breach 
Rejection of claim 
and penalty of up 
to 20 times the 
excess amount 
claimed due to up 
coding/unbundling/ 
unnecessary 
procedures, to 
SHA, suspension 
of hospital 
 
 
 
 
 
De-empanelment/ 
blacklisting 
 
 
 
Wrongful 
beneficiary
```

**Answer the model produced:**

```
- Food services are listed as a component of the AB PM‑JAY benefit package.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "Are food services provided to the patient?"

---

## Item 32  ·  `C_pipeline`

**Question:** Are out-patient department (OPD) expenses covered?

**Context the model was given:**

```
11
NHM
National Health Mission
NIC
National Informatics Centre
NFSA
National Food Security Act
NGO
Non-Governmental Organisation
NIMS
Nizam’s Institute of Medical Sciences
NSS
National Service Scheme
NTMS
National Transaction Management 
System
OOPE
Out-of-Pocket Expenditure
OPD
Out-Patient Department
OTP
One-Time Password
ORS
Online Referral System
PDS
Public Distribution System
PMAM
Pradhan Mantri Arogya Mitra
PPP
Public–Private Partnership
PREA
Pradhan Mantri Rashtriya e-Arogya
PRI
Panchayati Raj Institution
PwD
Persons with Disabilities
SAFU
State Anti-Fraud Unit
SECC
Socio-Economic Caste Census
SHA
State Health Agency
SHG
Self-Help Group
SOP
Standard Operating Procedure
TKR
Total Knee Replacement
TMS
Transaction Management System
TPA
Third Party Administrator
UHC Utilizing Scan and Share, an ABHA-
based system, patients can conveniently register for Out Patient Department (OPD) appointments by 
scanning a QR code displayed at the OPD registration counter that allows them to instantly share their 
ABHA profile with hospitals, significantly reducing waiting time and eliminating long queues. Fig. This data helps in customising care plans to individual patient needs, ensuring high-quality healthcare 
services. F. Streamlined OPD Registration through ‘Scan and Share’
The implementation of ’Scan-and-Share’ facilities has significantly reduced patient waiting times. QR 
codes facilitate a more efficient queue management process, thus reducing  the workload on 
Outpatient Department (OPD) staff. G. diagnostic and High-end histopathology (Biopsies) and advanced serology investigations 
packages can be booked as a separate add-on procedure, if required. Surgical packages are all 
inclusive and do not permit addition of other diagnostic packages. 9. Food to patient 
10. Pre and Post Hospitalization expenses: Expenses incurred for consultation, diagnostic tests and 
medicines prior to admission of the patient in the same hospital and cost of diagnostic tests and 
medicines up to 15 days after discharge from the hospital for the same ailment / surgery. 11. Any other expenses related to the treatment of the patient in the hospital. For Day Care Treatment expenses shall include: 
1. Registration charges 
2. Surgeons, anesthetists, Medical Practitioners, consultants’ fees, etc.
```

**Answer the model produced:**

```
Not available in documents.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "Are out-patient department (OPD) expenses covered?"

---

## Item 33  ·  `C_pipeline`

**Question:** How is the scheme funded?

**Context the model was given:**

```
2.5  Funding of the Scheme
AB PM-JAY is a centrally-sponsored scheme, with costs shared between the Central and State 
governments. The Government of India defines a national ceiling for the amount payable per family, 
setting the maximum limit for Centre’s contribution to the overall expenditure. Premium Determination
In states implementing the scheme in ‘Insurance’ mode, the premium is determined through an open 
tendering process, conducted each time the contract period of the insurance agency expires. For the states 
implementing in ‘Trust’ mode, the Government of India has set a maximum ceiling for the estimated 
annual premium. As of now, this amount is fixed at Rs. 1052 per family annually. An additional Rs. 50 per health financing schemes. Expansion of Beneficiary Base under AB PM-JAY
AB PM-JAY has consistently evolved to expand its beneficiary base and improve access to quality 
healthcare across India. Initially launched to cover 10.74 crore families identified under SECC 2011 and 
RSBY, the scheme was revised in 2022 to 12 crore families, accounting for the country’s 11% decadal 
population growth. Further strengthening its inclusivity, the 2023 interim budget announced the inclusion of 37 lakh families 
of frontline workers such as 
, Anganwadi Workers (AWWs), and 
Accredited Social Health Activist (ASHAs)
Anganwadi Helpers (AWHs) into PMJAY. Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) 
• Designed to create demand-driven healthcare reforms that meet immediate hospitalisation needs 
of the eligible beneficiary population 
• Provides cashless healthcare coverage to eligible beneficiaries, thereby protecting them from 
catastrophic health expenditure
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana is the world’s largest publicly-funded health 
insurance scheme,
15.14 crore eligible PM-JAY 
 providing financial protection for hospitalisation to over 
families and additional 8.57 crore state specific schemes families - covering more than 80 crore 
beneficiaries. The scheme offers comprehensive coverage for a broad spectrum of secondary and tertiary 6
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana 
(AB PM-JAY) is a flagship health assurance scheme of 
the Government of India aimed at providing financial 
protection against catastrophic health expenditures 
to economically vulnerable families. It offers health 
cover of up to ₹5 lakh per family per year for 
secondary and tertiary hospitalization, covering 
a wide range of medical and surgical procedures 
through a large network of empanelled public and 
private hospitals across the country. By adopting a 
cashless and paperless service model and focusing on 
inclusivity, AB PM-JAY seeks to reduce out-of-pocket 
expenses, improve access to quality healthcare, and 
strengthen India’s progress towards universal health 
coverage. AB PM-JAY
```

**Answer the model produced:**

```
1. The scheme is centrally‑sponsored, with the Central and State governments jointly bearing the expenditure.
2. The Government of India fixes a national ceiling that caps the Centre’s contribution per family.
3. In states that operate the scheme in **Insurance** mode, the premium is set through an open tender each time the insurance contract expires.
4. In states that operate the scheme in **Trust** mode, the Government of India caps the estimated annual premium at Rs 1052 per family, plus an additional Rs 50 for each health‑financing scheme.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "How is the scheme funded?"

---

## Item 34  ·  `C_pipeline`

**Question:** What health packages are covered under PM-JAY?

**Context the model was given:**

```
6
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana 
(AB PM-JAY) is a flagship health assurance scheme of 
the Government of India aimed at providing financial 
protection against catastrophic health expenditures 
to economically vulnerable families. It offers health 
cover of up to ₹5 lakh per family per year for 
secondary and tertiary hospitalization, covering 
a wide range of medical and surgical procedures 
through a large network of empanelled public and 
private hospitals across the country. By adopting a 
cashless and paperless service model and focusing on 
inclusivity, AB PM-JAY seeks to reduce out-of-pocket 
expenses, improve access to quality healthcare, and 
strengthen India’s progress towards universal health 
coverage. AB PM-JAY PM-JAY, an additional shared top-up cover upto 
5 lakh per year will be available. Rs. • For the senior citizens of the age of 70 years and above in the families which are not covered at 
present under AB PM JAY or any other government funded health insurance scheme, a shared cover 
-
up to Rs  5 lakh per year will be available. • To ensure that beneficiaries claim benefits under only one scheme, senior citizens aged 70 years and 
above who are covered under various schemes such as CGHS, ECHS, and Ayushman CAPF, with 
similar provisions available under State/UT healthcare schemes would be required to opt for any Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) 
• Designed to create demand-driven healthcare reforms that meet immediate hospitalisation needs 
of the eligible beneficiary population 
• Provides cashless healthcare coverage to eligible beneficiaries, thereby protecting them from 
catastrophic health expenditure
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana is the world’s largest publicly-funded health 
insurance scheme,
15.14 crore eligible PM-JAY 
 providing financial protection for hospitalisation to over 
families and additional 8.57 crore state specific schemes families - covering more than 80 crore 
beneficiaries. The scheme offers comprehensive coverage for a broad spectrum of secondary and tertiary 9
Over the past decade, India has witnessed significant reforms in the healthcare financing 
landscape, marked by the introduction and expansion of several state and centrally 
sponsored health insurance schemes aimed at improving access to quality healthcare. In line with India’s commitment towards Universal Health Coverage (UHC) and the 
Sustainable Development Goals. The Ayushman Bharat Pradhan Mantri Jan Arogya 
Yojana (AB PM-JAY) was launched in September 2018 as a flagship health assurance 
initiative of the Government of India. AB PM-JAY is an entitlement-based scheme that provides financial protection against 
catastrophic health expenditure by offering an annual health cover of ₹5 lakh per family
```

**Answer the model produced:**

```
Not available in documents.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "What health packages are covered under PM-JAY?"

---

## Item 35  ·  `C_pipeline`

**Question:** What is the Hospital Empanelment Module (HEM)?

**Context the model was given:**

```
– covered person, medical condition – symptoms, diagnosis, treatment, policy exclusions, period, 
available sum insured, pre-agreed tariff/package rate, empaneled hospital etc. In PMJAY, claim adjudication is done through integrated workflows between three key systems – 
Beneficiary Identification System (BIS), Transaction Management System (TMS) and Hospital 
Empanelment Module (HEM). The key tasks are performed under Transaction Management 
System(TMS), partially at the time of Pre-authorization by Pre-authorization Processing Doctor 
(PPD) and later at the time of final claim settlement by Claim Processing Doctor (CPD) based on the 
documents received from hospital. Process of Empanelment 
 
5.1 Application and Registration on the Portal 
● 
It is mandatory that the hospitals willing to get empanelled under the scheme 
are registered in the “Health Facility registry” under Ayushman Bharat Digital 
Mission. The hospital can get themselves registered using the web based 
portal (https://nhpr.abdm.gov.in/hfrAdmin/login) 
● 
Hospital will register through User Management Portal (UMP) portal (at URL : 
https://ump.pmjay.gov.in) for creation of Hospital Engagement Module (HEM) 
and create logins of HEM Portal to initiate registration. ● 
Further, using the credentials created using UMP for HEM module, Hospital 
will login to the HEM Module and initiate the registration process. URL for 
HEM portal (https://hem.nha.gov.in)  
● Implementation of AB PM-JAY scheme in Odisha and Delhi
The successful implementation of the 
PM JAY scheme in Odisha and Delhi has seen significant 
AB 
-
progress, particularly in the area of hospital empanelment. In both states, a growing network of public 
and private hospitals has been brought under the scheme, enhancing access to quality healthcare for 
economically vulnerable populations. C. Rollout of revamped Version of HEM Module
A robust platform to empanel healthcare providers by the states and UTs has been developed by NHA 
and is now revamped. The ey features of HEM 2.0 includes:
k
i. Alerts and Notifications: Timely updates and reminders for approvals and actions will be 
 
provided. ● 
Further, using the credentials created using UMP for HEM module, Hospital 
will login to the HEM Module and initiate the registration process. URL for 
HEM portal (https://hem.nha.gov.in)  
● 
Once the healthcare provider has filled the application, the verification and 
approval process will be undertaken by the SHA/SEC. Only those healthcare 
providers will be allowed to get empaneled under the scheme who have 
been registered as an establishment under the relevant central or state acts 
(if applicable). 5.1.1 Option 1: Fast-Track Empanelment 
● 
Hospitals holding NABH accreditation / AB PM-JAY certification for relevant 
specialty may be fast-tracked for empanelment without physical verification.
```

**Answer the model produced:**

```
1. HEM is the Hospital Empanelment Module, an online portal (https://hem.nha.gov.in) where hospitals log in with credentials created on the User Management Portal to initiate their empanelment registration.
2. Through HEM, hospitals submit their application, after which the State Health Authority/State Empanelment Committee verifies the details and grants approval.
3. The module provides alerts and notifications to remind hospitals of pending approvals and required actions.
4. Only providers registered as establishments under the relevant central or state acts are eligible for empanelment via HEM.
5. Hospitals with NABH accreditation or AB PM‑JAY certification for the relevant specialty can use a fast‑track option in HEM, bypassing physical verification.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "What is the Hospital Empanelment Module (HEM)?"

---

## Item 36  ·  `C_pipeline`

**Question:** What is the Transaction Management System (TMS)?

**Context the model was given:**

```
In PMJAY, claim adjudication is done through integrated workflows between three key systems – 
Beneficiary Identification System (BIS), Transaction Management System (TMS) and Hospital 
Empanelment Module (HEM). The key tasks are performed under Transaction Management 
System(TMS), partially at the time of Pre-authorization by Pre-authorization Processing Doctor 
(PPD) and later at the time of final claim settlement by Claim Processing Doctor (CPD) based on the 
documents received from hospital. AB PM-JAY 2.0 - Key Applications 
Beneficiary Identification
System (BIS) 
Hospital Empanelment
Management (HEM) 
Transaction Management
System- Provider
(TMS-provider) 
Central Grievance Redressal
Management System (CGRMS) 
SAMVAAD
Learning Management
System (LMS) 
IT Helpdesk
As a completely paperless scheme, AB PM-JAY relies heavily on a robust IT backbone to ensure seamless 
implementation. Core IT Applications for AB PM-JAY implementation include: 
A. User Management Portal (UMP)
B. Transaction Management System – Provider
E. Transaction Management System – Payer
F. Hospital Empanelment Module (HEM)
J. Information Technology
```

**Answer the model produced:**

```
- The Transaction Management System (TMS) is one of the three integrated IT systems that enable claim adjudication in AB PM‑JAY.  
- It processes transactions at two stages: pre‑authorization by the Pre‑authorization Processing Doctor and final claim settlement by the Claim Processing Doctor using hospital‑provided documents.  
- TMS operates through distinct modules for providers and for payers, forming a core component of the scheme’s paperless IT backbone.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "What is the Transaction Management System (TMS)?"

---

## Item 37  ·  `C_pipeline`

**Question:** What is the role of Pradhan Mantri Arogya Mitra (PMAM)?

**Context the model was given:**

```
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) 
• Designed to create demand-driven healthcare reforms that meet immediate hospitalisation needs 
of the eligible beneficiary population 
• Provides cashless healthcare coverage to eligible beneficiaries, thereby protecting them from 
catastrophic health expenditure
Ayushman Bharat Pradhan Mantri Jan Arogya Yojana is the world’s largest publicly-funded health 
insurance scheme,
15.14 crore eligible PM-JAY 
 providing financial protection for hospitalisation to over 
families and additional 8.57 crore state specific schemes families - covering more than 80 crore 
beneficiaries. Scheme for providing treatment, in addition to the hospitals empanelled 
under the Ayushman Bharat Pradhan Mantri Jan Arogya Yojana, as 
specified by the National Health Authority; 
● 
Coordinate with State Health Agency to implement measures required for 
the detection and prevention of fraud or misuse of the Scheme or its 
benefits; 
 
4.3 Role of State Health Agency (SHA) 
● 
The SHA will identify and empanel hospitals with trauma and poly trauma 
care facilities that are essential for managing road accidents. Hospital Administrator
Doctors
Hospital Support Staff
Empanelled Healthcare Providers (EHCPs)
Pradhan Mantri Arogya Mitras
(PMAMs)/Medical Coordinator
(Medco)
Development Partners 
State Ministers 
Chief Secretaries 
Principal Secretaries from
Health & Allied Dept. Directors (Health, Family Welfare) 
CEO, SHA
Policy Level: State
Mission Director NHM
State Health Agency (SHA):
Vertical Heads 
Team Members from SHA 
ISAS, Insurance Companies 
Programme Management Personnel: State 
Development Partners/ PMUs 
Call Centre Agents 
Service Delivery Level: State 
PRIS: Elected Representatives,
Municipal Commissioners etc. Policy, Planning and Monitoring Level: District
District Magistrates 
CMHO/CS, Deputy CMHOS 
Stakeholder Mapping for Ayushman Bharat Digital Mission (ABDM)
S. No. District Guidelines for Utilisation of Claim Revenues by Government Hospitals Under Ayushman Bharat PM-JAY
5
Guidelines for Utilisation 
of Claim Revenues by 
Government Hospitals Under 
Ayushman Bharat PM-JAY
Introduction
1.1	
The Government of India launched the Ayushman Bharat Pradhan Mantri Jan Arogya 
Yojana (PM-JAY) in September 2018. The core aim of this scheme is to reduce the 
severe financial burden on the poor and vulnerable communities and ensure their 
access to quality health services, to accelerate India’s progress towards achievement 
of Universal Health Coverage (UHC). PM-JAY covers bottom 40 percent of poor and 
vulnerable population or about 10.74 crore households.
```

**Answer the model produced:**

```
- Serve as liaison personnel who facilitate beneficiary access to empanelled hospitals and assist with claim‑related processes.  
- Support coordination between healthcare providers, hospital administrators, and the State Health Agency to ensure smooth delivery of PM‑JAY services.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "What is the role of Pradhan Mantri Arogya Mitra (PMAM)?"

---

## Item 38  ·  `C_pipeline`

**Question:** What is the role of State Health Agencies in implementing PM-JAY?

**Context the model was given:**

```
At the operational level, State Health 
Agencies (SHAs) play a critical role in implementing continuous monitoring, 
conducting audits, and undertaking timely actions to identify, prevent, and 
address fraudulent and non-compliant practices. This section of the Compendium captures and showcases noteworthy best 
practices adopted by States and Union Territories since the inception of AB PM-
JAY, highlighting innovative approaches, institutional strengthening, and effective 
interventions in the areas of audit, compliance, and fraud management that have 
contributed to safeguarding the scheme and enhancing its overall governance. State Health Authority
The State Health Agency/Authority (SHA) acts as the nodal body for implementing AB PM–JAY at the state 
level. The SHA is 
appointed by the state government, who also serves as the ex-officio Member-
led by a CEO 
Secretary of the SHA’s governing body. SHA may recruit additional staff or engage an Implementation 
 
Support Agency for effective implementation of the AB PM-JAY scheme. Key Functions of SHA:
Ÿ Overseeing overall implementation of AB PM-JAY in the state
Ÿ Establishing institutional infrastructure at state and district level
Ÿ Selecting the implementation model and engaging insurance companies or ISAs accordingly
Ÿ Managing beneficiary database to ensure beneficiaries of their rightful  entitlements 59
AUDIT AND
COMPLIANCE
The National Health Authority (NHA) has instituted a comprehensive and 
robust audit and fraud management framework under AB PM-JAY, anchored 
by the National Anti-Fraud Unit (NAFU) and operationalised through the 
State Anti-Fraud Units (SAFUs). At the operational level, State Health 
Agencies (SHAs) play a critical role in implementing continuous monitoring, Health Agency was reconstituted as the National Health Authority on 2nd January 2019, under 
Gazette Notification Registered No. DL –(N) 04/0007/2003-18. 1.3 STATE HEALTH AGENCIES 
SHA is a nodal agency responsible for implementation of AB PM-JAY in the State/UT is headed by 
CEO. SHA can hire required additional staff, engage Implementation Support Agency (ISA)/Insurer 
for implementation of the scheme. CEO, SHA is appointed by the State government and is ex-officio 
member secretary of the Governing Council of the SHA. Along with day to day operations of 
implementation of AB PM-JAY in the state, SHA is also responsible for data sharing, verification and 
validation of family members, IEC, monitoring of the scheme etc. 1.3.1 
Entitled Beneficiaries
```

**Answer the model produced:**

```
- Oversees overall implementation of AB PM‑JAY within the state, establishing institutional infrastructure at state and district levels.  
- Selects the implementation model and engages insurance companies or Implementation Support Agencies, while recruiting additional staff as needed.  
- Manages the beneficiary database, including data sharing, verification, validation of family members, IEC activities, and scheme monitoring.  
- Conducts continuous monitoring, audits, and timely actions to detect and prevent fraudulent or non‑compliant practices.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "What is the role of State Health Agencies in implementing PM-JAY?"

---

## Item 39  ·  `C_pipeline`

**Question:** What is the turnaround time for claim settlement?

**Context the model was given:**

```
Feedback – Post resolution of the grievances, beneficiaries can provide feedback on the 
resolution provided against the grievance. H. Turnaround Time (TAT) for NON-SOS Grievances 
The Turnaround Time (TAT) for Non-SOS grievances is fifteen days from receipt of grievances in CGRMS 
2.0 portal. I. This proactive approach ensures that 
grievances are identified and resolved quickly, enhancing the overall satisfaction of beneficiaries. Auto Escalation
Grievances that remain unresolved within the prescribed TAT or where no action is taken by the Revised Turnaround Time for SOS Grievances 
The Turnaround Time (TAT) for SOS grievances was reduced from six hours to five hours ensuring a 
faster response and resolution for urgent matters within the CGRMS portal. F. Revised Comprehensive Guidelines for Handling Public Grievances on CPGRAMS
As per OM dated October 7, 2024, the maximum resolution time for cases in CPGRAMS has been 
reduced to 21 days. Grievances marked as priority by the system, or those requiring urgent attention, 
will be addressed promptly and resolved within a maximum of 3 days. G. such as claim turnaround time, pendency, forced Preauth approvals, etc. • Supported two major regional workshops on Claim Adjudication and capacity building of 
Ayushman Mitra, impacting over 18 states and UTs. B. Data Analytics for Claims Management
Provided analytical support for claims pendency analysis across 22 states. C. IT System Strengthening and Integration
Facilitated the re-engineering of the Claims Adjudication process through extensive consultations with 
SHAs, documenting legacy challenges in TMS 1.0, and supporting the development, testing, and 
successful pan-India deployment of TMS 2.0 with systemic upgrades. D. Note- Please refer the Uniform TAT section for Private and Public EHCP Turnaround Time.10 
 
10 10.1 Uniform TAT section for Private and Public EHCP Turnaround Time
```

**Answer the model produced:**

```
Not available in documents.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "What is the turnaround time for claim settlement?"

---

## Item 40  ·  `C_pipeline`

**Question:** Who is a State Nodal Agency (SNA)?

**Context the model was given:**

```
The State Nodal Agency funded the entire initiative and provided oversight. Health Agency was reconstituted as the National Health Authority on 2nd January 2019, under 
Gazette Notification Registered No. DL –(N) 04/0007/2003-18. 1.3 STATE HEALTH AGENCIES 
SHA is a nodal agency responsible for implementation of AB PM-JAY in the State/UT is headed by 
CEO. SHA can hire required additional staff, engage Implementation Support Agency (ISA)/Insurer 
for implementation of the scheme. CEO, SHA is appointed by the State government and is ex-officio 
member secretary of the Governing Council of the SHA. Along with day to day operations of 
implementation of AB PM-JAY in the state, SHA is also responsible for data sharing, verification and 
validation of family members, IEC, monitoring of the scheme etc. 1.3.1 
Entitled Beneficiaries State Health Authority
The State Health Agency/Authority (SHA) acts as the nodal body for implementing AB PM–JAY at the state 
level. The SHA is 
appointed by the state government, who also serves as the ex-officio Member-
led by a CEO 
Secretary of the SHA’s governing body. Key Functions of SHA:
Ÿ Overseeing overall implementation of AB PM-JAY in the state
Ÿ Establishing institutional infrastructure at state and district level
Ÿ Selecting the implementation model and engaging insurance companies or ISAs accordingly
Ÿ Managing beneficiary database to ensure beneficiaries of their rightful  entitlements NHA serves as the nodal agency for the convergence of health insurance/assurance schemes run by 
central and state ministries, departments, PSUs, PSBs, and autonomous institutions. To achieve this, NHA 
has developed a robust IT platform, empaneled a network of healthcare providers across India, and 
established collaborations with various ministries, departments, and implementing agencies. These 
include the Ministry of Home Affairs (MHA), MoHFW, Ministry of Labour and Employment (MoLE), 
Ministry of Social Justice and Empowerment (MoSJE), Ministry of Women and Child Development,
```

**Answer the model produced:**

```
- The State Nodal Agency (SNA) is the State Health Agency/Authority (SHA) appointed by the state government.  
- It is headed by a CEO who serves as the ex‑officio member‑secretary of the SHA’s governing council.  
- The SNA funds the entire AB PM‑JAY initiative in the state and provides overall oversight.  
- It is responsible for implementing the scheme, including hiring staff, engaging ISAs/insurers, managing beneficiary data, and monitoring performance.
```

**Your label (Y / P / N):** `____`   →  in `human_labels.json`, key "C_pipeline" → "Who is a State Nodal Agency (SNA)?"

---
