# Cited pages evaluation

2026-12-23 14:50 · nist cloud computing.pdf · bge-m3 · 72 chunks of up to 200 words, 40 words overlap · 5 chunks per question · llama3.2:3b at temperature 0

**69 of 89 tested questions pass (78%)**

Failed: 1, 16, 18, 25, 26, 37, 38, 39, 40, 62, 63, 65, 71, 72, 85, 87, 92, 93, 94, 95

Not tested, the search missed: 9, 22, 27, 32, 33, 34, 36, 57, 70, 74, 89

Passed questions that cited more than one page: 12 of 69

| # | Question | Expected page | LLM cited | Result |
|---|---|---|---|---|
| 1 | What real-world comparison is used to explain the cloud carrier's job? | 7 | 15 | FAIL |
| 2 | Who put NIST in charge of leading the US government's cloud standards work? | 8 | 8 | pass |
| 3 | In what month and year did NIST officially start its cloud work? | 8 | 8 | pass |
| 4 | What are the 5 characteristics every cloud service has, according to NIST? | 8 | 8 | pass |
| 5 | What groups did NIST set up to work on the government's move to the cloud? | 8 | 8 | pass |
| 6 | Is the reference architecture a blueprint of one particular cloud system? | 9 | 9 | pass |
| 7 | Over what period was the working group behind the reference architecture active? | 9 | 7, 9 | pass |
| 8 | Can an actor in the reference architecture be a company, or only a person? | 10 | 7, 10 | pass |
| 9 | If I buy cloud services through a broker, do I know which providers are behind it? | 11 |  | not tested |
| 10 | Can a customer get a better deal on a provider's prices and contract terms? | 12 | 12, 15 | pass |
| 11 | Besides quality of service, what else can an SLA with a cloud provider cover? | 12 | 12 | pass |
| 12 | What does a customer do, step by step, to start using a cloud service? | 12 | 12 | pass |
| 13 | Who typically uses software as a service? | 13 | 13, 14 | pass |
| 14 | How do SaaS providers charge their customers? | 13 | 13 | pass |
| 15 | Who are the typical users of a PaaS platform? | 13 | 13, 14 | pass |
| 16 | What do IaaS customers pay for? | 13 | 14 | FAIL |
| 17 | What does a PaaS provider give developers to help them build and deploy apps? | 14 | 14 | pass |
| 18 | Why does IaaS give customers more control than SaaS or PaaS? | 14 | 16, 23 | FAIL |
| 19 | What is a cloud auditor trying to achieve when examining a service's controls? | 15 | 15, 15 | pass |
| 20 | How can an auditor help with keeping data for the right amount of time? | 15 | 15 | pass |
| 21 | What is a transport agent? | 16 | 16 | pass |
| 22 | Which kinds of cloud customers never see or touch the operating system? | 16 |  | not tested |
| 23 | In IaaS, who is responsible for the guest operating systems on the virtual machines? | 16 | 16 | pass |
| 24 | What does the middleware layer provide? Give examples. | 16 | 16, 20 | pass |
| 25 | In an outsourced community cloud, who hosts the servers? | 18 | 19 | FAIL |
| 26 | In an on-site community cloud, can I use other member organizations' resources, or only my own? | 18 | 23 | FAIL |
| 27 | Does a SaaS app have to run on IaaS virtual machines? | 20 |  | not tested |
| 28 | Are virtual machines the only way to abstract the physical hardware? | 20 | 20 | pass |
| 29 | What is the control part of the resource abstraction and control layer responsible for? | 20 | 20 | pass |
| 30 | Besides computers and networks, what building-related resources belong to the physical layer? | 20 | 20 | pass |
| 31 | Why are the components drawn in layers stacked on top of each other? | 20 | 20 | pass |
| 32 | Can a cloud customer touch the provider's physical hardware directly? | 21 |  | not tested |
| 33 | How does a cloud provider handle its customers' accounts and problems? | 21 |  | not tested |
| 34 | What does a cloud provider do with service contracts? | 21 |  | not tested |
| 35 | What does inventory management do? | 21 | 21 | pass |
| 36 | How does a cloud provider deal with invoices and payments? | 21 |  | not tested |
| 37 | How does a cloud provider decide what to charge, and handle promotions? | 22 | 12, 14 | FAIL |
| 38 | If I move my virtual machines to another IaaS provider, what do I do with the old provider's custom add-ons in the images? | 22 | 23 | FAIL |
| 39 | To be able to leave a SaaS provider, how should I export and back up my data? | 22 | 31 | FAIL |
| 40 | Which layers of the cloud architecture does security concern? | 22 | 23 | FAIL |
| 41 | What security requirements do cloud systems still need to meet? | 23 | 23 | pass |
| 42 | What security issue is emphasized for SaaS? | 23 | 23 | pass |
| 43 | Why is hypervisor security important in IaaS? | 23 | 23 | pass |
| 44 | Why do SaaS, PaaS and IaaS have different attack surfaces? | 23 | 23 | pass |
| 45 | Why is workload isolation less of a concern in a private cloud? | 23 | 23 | pass |
| 46 | Does an outsourced private cloud need perimeter protection? | 23 | 23 | pass |
| 47 | Why is security a shared responsibility in the cloud? | 23 | 23, 24 | pass |
| 48 | Who manages the first admin accounts in IaaS? | 23 | 23 | pass |
| 49 | What are examples of PII? | 24 | 24 | pass |
| 50 | What does the Federal CIO Council say about privacy? | 24 | 24 | pass |
| 51 | Does cloud computing create privacy challenges? | 24 | 24 | pass |
| 52 | What is taxonomy? | 25 | 25 | pass |
| 53 | What does a taxonomy usually contain? | 25 | 25 | pass |
| 54 | How many levels does the cloud taxonomy have? | 25 | 25 | pass |
| 55 | What is level 1 of the cloud taxonomy? | 25 | 25 | pass |
| 56 | What is level 4 of the cloud taxonomy? | 25 | 25, 27, 29 | pass |
| 57 | What is cloud distribution? | 27 |  | not tested |
| 58 | What does cloud access mean? | 27 | 27 | pass |
| 59 | What does service deployment mean in the taxonomy? | 27 | 27 | pass |
| 60 | What does integrity mean in information security? | 27 | 27 | pass |
| 61 | How was the NIST reference architecture produced? | 9 | 9 | pass |
| 62 | Who is the main stakeholder in cloud computing? | 12 | 14 | FAIL |
| 63 | Who typically uses IaaS? | 13 | 14 | FAIL |
| 64 | What does a PaaS provider manage and run for its customers? | 14 | 14 | pass |
| 65 | What kinds of improvements can a broker add in service intermediation? | 15 | 9 | FAIL |
| 66 | Can IaaS customers choose which operating system to run? | 16 | 16 | pass |
| 67 | What is the goal of resource abstraction? | 20 | 20 | pass |
| 68 | What does confidentiality mean in information security? | 27 | 27 | pass |
| 69 | What does availability mean in information security? | 27 | 27 | pass |
| 70 | Can an IaaS customer configure host firewalls? | 28 |  | not tested |
| 71 | What does service consumption mean for a cloud broker? | 28 | 16 | FAIL |
| 72 | What is service provision? | 28 | 27, 20 | FAIL |
| 73 | What is a performance audit? | 28 | 15, 28 | pass |
| 74 | What is cloud bursting? | 29 |  | not tested |
| 75 | In the taxonomy, what does provisioning/configuration mean? | 29 | 29 | pass |
| 76 | What is a mobile endpoint? | 29 | 29 | pass |
| 77 | How is a fixed endpoint different from a mobile one? | 29 | 29, 35 | pass |
| 78 | What do CRM applications cover? | 31 | 31 | pass |
| 79 | What is an ERP system used for? | 31 | 31 | pass |
| 80 | What do document management applications do? | 31 | 31 | pass |
| 81 | What do financial applications do as a SaaS example? | 31 | 31 | pass |
| 82 | What does social networking software do? | 31 | 31 | pass |
| 83 | What is business intelligence as a PaaS service? | 31 | 31 | pass |
| 84 | Does PaaS offer only relational databases, or NoSQL too? | 31 | 31 | pass |
| 85 | What do PaaS development and testing platforms offer? | 31 | 28 | FAIL |
| 86 | What does a backup and recovery service cover in IaaS? | 31 | 31 | pass |
| 87 | What is the compute service in IaaS? | 31 | 28 | FAIL |
| 88 | What is a CDN used for? | 32 | 32 | pass |
| 89 | What can IaaS storage be used for? | 32 |  | not tested |
| 90 | Why would someone use services management tools for cloud infrastructure? | 32 | 32 | pass |
| 91 | What does SAJACC stand for? | 33 | 33 | pass |
| 92 | Which NIST publication defines cloud computing? | 34 | 1, 8 | FAIL |
| 93 | Which NIST publication covers security and privacy in public cloud computing? | 34 | 7, 35 | FAIL |
| 94 | What is NIST SP 800-146 about? | 34 | 2, 16 | FAIL |
| 95 | Which NIST publication lists recommended security controls for federal systems? | 34 | 3, 8, 35 | FAIL |
| 96 | How does cloud computing help CIOs? | 8 | 8, 15 | pass |
| 97 | Does an SLA only contain the provider's promises? | 12 | 12 | pass |
| 98 | How are PaaS customers billed? | 13 | 13, 14 | pass |
| 99 | What do SaaS collaboration tools let users do? | 31 | 31 | pass |
| 100 | Do agencies need to put a clause in cloud contracts? | 15 | 15 | pass |
