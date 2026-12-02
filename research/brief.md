# Avica Public Tech: sector brief

A short orientation for trainers and content authors. Everything here describes the fictional company Avica Public Technology Ltd ("Avica") and its fictional customers. The position is at 30/11/2026.

## What Avica does

Avica is a UK GovTech supplier. It builds, hosts and supports software that public bodies use to run frontline services, and it runs some of those services on their behalf. It has about 640 staff. Revenue for FY2026 (year to 30 September) was £84.6m, about two-thirds of it recurring.

It has five offices: the head office at Linnet House, London SE1, plus Leeds (managed services), Bristol (digital and payments), Belfast (engineering) and Altrincham (customer support).

Its customers are mainly local councils, with some housing associations, NHS trusts and central government bodies. The products are:

- **Avica Ratewise.** Revenues and benefits: council tax, business rates (NNDR), Housing Benefit and Council Tax Reduction. Ratewise Cloud is the hosted version; **Ratewise Classic** is the older on-premises edition that customers are being moved off.
- **Avica Paylane.** Income management and payments: card, telephone, direct debit and cash posting.
- **Avica Frontdoor.** The resident portal and online forms.
- **Avica Keyhold.** Housing management: rents, repairs and tenancies.
- **Avica Kindred.** Case management for social care.
- **Avica Casefile.** Case management for regulators and licensing bodies.
- **Avica Pathway.** Patient flow and appointments for NHS trusts.
- **Managed Revenues & Benefits Service (MRB).** An outsourced processing service, run from the Leeds processing centre for five councils.
- **Ratewise Assist.** An AI assistant for benefits assessors, at pilot stage.

## How the business works

**Winning work.** Public bodies buy through regulated procurement. Most cloud software is called off the government's G-Cloud framework, where the contracts are short (usually up to four years) and the terms are standard. Larger or more complex deals go through competitive tendering. Since 24/02/2025 that tendering has run under the Procurement Act 2023, which brought new procedures (open and competitive flexible), transparency notices and a central digital platform. Contracts awarded before then still run under the old 2015 regulations.

Bids are scored on quality and price, usually with a heavy quality weighting covering:

- social value;
- security;
- data protection;
- implementation approach.

The Bids team runs a bids@ shared mailbox for clarifications and portal notices.

**Delivering.** Each new contract or re-platforming becomes an implementation project. A project moves through these stages:

1. initiation;
2. design;
3. configuration;
4. data migration (several trial loads);
5. user acceptance testing;
6. go-live;
7. hypercare.

Project managers file a monthly status report with RAG, percentage complete, days used against budget, and the key risk. Changes to scope go through change requests. Chargeable changes should be invoiced, but not all of them are.

**Supporting.** The Customer Service Desk takes tickets by portal, email and phone (servicedesk@). Priorities run from P1 to P4, each with a resolution SLA (4, 8, 40 and 80 hours). Serious outages become major incidents (Sev 1 or Sev 2). A post-incident review (PIR) is due within 14 days of a major incident, and service credits may be payable under the SLA schedule. Escalations are recorded on a SharePoint list.

**Managed service.** The processing teams assess new benefit claims and changes of circumstances, discounts and relief applications. Their performance is measured in average days to process and the percentage completed within target. A sample of completed work is quality-checked (QC), and each client gets a monthly performance report and a quarterly service review.

**Billing.** Annual subscriptions are invoiced annually, quarterly or monthly in advance. Prices rise each April under a CPI uplift clause. Council invoices need a valid purchase order. Disputes and overdue debts are worked from the accounts.receivable@ mailbox.

## Regulation and assurance

- **UK GDPR and the Data Protection Act 2018.** Avica is almost always a *processor*, and its council or NHS customer is the *controller*. Every contract has Article 28 terms. A DPIA is completed with the customer for each implementation, and high-risk processing has to go to the Data Protection Officer before sign-off. That includes social care data, children's data, AI processing and any proposed offshore access. Breaches must be reported to the controller without undue delay, so the controller can meet the ICO's 72-hour deadline.
- **Freedom of Information Act 2000.** Customers are subject to FOI, and requests sometimes reach Avica directly. They must be passed to the customer, not answered.
- **Information security.** ISO 27001 certified; Cyber Essentials Plus; NCSC Cloud Security Principles.
- **Payments.** Paylane is PCI DSS Level 1 assessed.
- **Welsh Language Standards.** These apply to Welsh councils and drive bilingual form requirements.
- **Revenues and benefits law.** Council tax and business rates bills are issued in March for the year starting 1 April. Recovery runs from reminders to summonses, which makes "annual billing" the busiest and riskiest period of the year. Housing Benefit is being replaced by Universal Credit for most working-age claimants, so councils rely on daily DWP data-share files.

## Customers to know

| Customer | What is going on |
|---|---|
| **Westmere Borough Council** | Strategic account. Ratewise, Paylane, Frontdoor and the managed service. Processing times have slipped since August. |
| **Harrowfield District Council** | Ratewise renewal at risk. A competitive flexible tender closes 11/12/2026. Disputed invoices, repeat escalations. |
| **Lindenshire County Council** | Kindred implementation is Red, with go-live forecast for May 2027. |
| **Northbridge City Council** | Ratewise Cloud migration in data migration, Amber. |
| **Kestrel Vale District Council** | Managed service client with a high QC failure rate. |
| **Saltmarsh District Council** | Still on Ratewise Classic, holding over past contract end. G-Cloud bid awaiting outcome. |

## What Copilot scenarios draw on

The scenarios draw on several sources:

- **Data:** the contracts register, support tickets, major incidents, escalations, project status reports, change requests, DPIAs, invoices, expense claims and managed-service work items.
- **Shared mailboxes:** servicedesk@, bids@ and accounts.receivable@.
- **Policies:** expenses, information security, data protection, bid governance and AI acceptable use.
- **Collaboration:** board and executive papers, plus Teams chats and meetings around the Harrowfield retention, the Lindenshire recovery and the Paylane incident.

Several realistic problems are planted for learners to find:

- expense claims that break policy;
- unbilled chargeable change requests;
- recurring certificate-expiry incidents;
- an overdue PIR;
- a DPIA approved despite proposed offshore access;
- sensitive data sitting where it should not be.
