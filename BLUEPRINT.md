# RUNOPS — AI Operations Agent for Indian SMEs
### Internal Product Blueprint & Implementation Bible
**Version 1.0 | May 2026 | CONFIDENTIAL**

---

## 1. WHAT WE ARE BUILDING

We are building an **AI-powered operations agent** that completely replaces the need for traditional ERP software (SAP, Oracle, Tally) for Indian manufacturers and distributors.

Instead of a dashboard, instead of training sessions, instead of 18-month implementations — a business owner talks to our agent in plain Hindi or English. The agent understands the business, connects to their existing inventory, logistics, and accounting systems, and **executes operations autonomously**.

We do not sell software. **We sell the outcome.**

> "Tell me your stock is low in Nagpur. I will find the supplier, negotiate the rate, raise the purchase order, and update your books — without you clicking a single button."

This is the category YC Summer 2026 calls **"Software for Agents"** and **"SaaS Challengers."** We are not building another copilot. We are replacing the entire category.

---

## 2. THE PROBLEM WE ARE SOLVING

### Who is suffering right now

Indian SMEs — specifically manufacturers and distributors with 20–500 employees — are caught in an impossible situation:

- **Too big for Tally/Excel** — they have multi-location inventory, multiple suppliers, GST compliance, credit management, and logistics coordination that spreadsheets cannot handle
- **Too small for SAP/Oracle** — SAP Business One starts at ₹4,000–₹6,000/user/month plus ₹40 lakh–₹2 crore implementation cost and 12–18 months of disruption
- **Abandoned by mid-market SaaS** — tools like Zoho and Busy are feature-complete but still require humans to operate dashboards, generate reports, and make decisions manually

### The numbers that matter

- 70% of ERP projects fail to meet business goals by 2027 (Gartner)
- 25% of ERP implementations fail catastrophically
- 35,000 companies in India already use enterprise ERP — but that is less than 5% of businesses that need it
- The other 95% are running blind

### What actually breaks

A textile distributor in Surat manages 12 suppliers, 4 warehouses, 200+ SKUs, and 80 active buyers. Every day they are:

- Manually calling suppliers to check stock
- WhatsApping their warehouse managers for inventory counts
- Preparing GST filings from Excel sheets at month end
- Missing reorder points because no one is watching
- Losing margin because they cannot negotiate at scale

Our agent watches all of this 24/7 and acts.

---

## 3. WHAT WE ARE BUILDING — TECHNICAL ARCHITECTURE

### 3.1 The Three Layers

```
┌─────────────────────────────────────────────────────┐
│                  CONVERSATION LAYER                  │
│   WhatsApp · Web Chat · Voice (Hindi/English)        │
└─────────────────────────┬───────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────┐
│                   AGENT BRAIN LAYER                  │
│   LLM Orchestration · Memory · Decision Engine       │
│   Task Planner · Permission Manager · Audit Logger   │
└──────┬──────────────┬──────────────┬────────────────┘
       │              │              │
┌──────▼──────┐ ┌─────▼──────┐ ┌───▼──────────────────┐
│  INTEGRATION│ │  DATA      │ │  EXECUTION           │
│  LAYER      │ │  LAYER     │ │  LAYER               │
│  APIs/MCPs  │ │  Storage   │ │  Actions & Workflows  │
└─────────────┘ └────────────┘ └──────────────────────┘
```

### 3.2 Conversation Layer — How Customers Talk to Us

**Primary Interface: WhatsApp Business API**

WhatsApp is chosen because:
- Every SME owner already uses it daily
- Zero learning curve — no app to download, no login to remember
- Supports text, voice notes, images (for invoice photos), and documents
- Works on ₹5,000 Android phones

**Secondary Interface: Web Chat Widget**

A simple embeddable chat widget that businesses can access from any browser. No mobile app initially.

**Voice Support (Phase 2):**

Integration with regional voice models that support Hindi, Gujarati, Marathi, and Tamil for business owners who prefer speaking over typing.

**What the interaction looks like:**

```
Owner (WhatsApp): "Bhai kitna stock bacha hai Nagpur mein?"
Agent: "Nagpur warehouse mein abhi yeh hai:
        - Cotton Yarn 40s: 2.4 MT (⚠️ LOW — reorder point 3 MT)
        - Polyester 150D: 8.1 MT (OK)
        - Dyed Fabric: 340 meters (OK)
       
       Cotton Yarn ke liye main Mehta Traders ko quote bhej deta hoon?"

Owner: "Haan bhej do, 5 MT ke liye"
Agent: "Done. Quote request send ki. Unka usual rate ₹187/kg hai.
        PO ready kar doon agar woh confirm karte hain?"
```

### 3.3 Agent Brain Layer — The Core

**LLM: Claude claude-sonnet-4-6 (Anthropic)**

- Primary reasoning and language model
- Handles Hindi-English code-switching natively
- Used for task planning, supplier communication drafting, and decision-making
- Called via Anthropic API

**Orchestration Framework: LangGraph**

- Manages multi-step agent workflows (e.g., check inventory → identify reorder need → find supplier → raise PO → update books)
- Handles long-running tasks that span hours or days
- Provides checkpointing so tasks survive interruptions

**Memory System:**

Two types of memory:

1. **Short-term (Conversation Memory):** Redis — stores the last 20 messages per user session, cleared after 24 hours of inactivity

2. **Long-term (Business Memory):** PostgreSQL — stores:
   - Business profile (name, GSTIN, bank details, supplier contacts)
   - Supplier preferences and historical rates
   - Inventory rules set by the owner (e.g., "always keep 3 MT minimum of Cotton Yarn")
   - Past decisions and outcomes

**Permission Manager:**

Before executing any action that touches money or external parties, the agent:
1. Explains what it is about to do
2. States the value/impact (e.g., "This PO is worth ₹9,35,000")
3. Asks for explicit confirmation OR executes autonomously if the owner has pre-authorized that action type

Permission levels:
- **Level 1 (Auto):** Read operations — check inventory, pull reports
- **Level 2 (Notify):** Low-value actions under ₹50,000 — agent executes and informs
- **Level 3 (Confirm):** High-value actions over ₹50,000 — agent asks before executing
- **Level 4 (Escalate):** Novel situations not seen before — agent describes options and waits

**Audit Logger:**

Every single action the agent takes is logged:
- Timestamp
- What action was taken
- Which data source was used
- What the business outcome was
- Who authorized it (owner, or auto)

This log is queryable by the owner: *"What did the agent do last week?"*

### 3.4 Integration Layer — How We Connect to Their Systems

This is the most critical technical layer. We use a combination of:

**A. Direct API Integrations (built by us)**

| System | What We Connect To | Data We Read/Write |
|--------|-------------------|-------------------|
| Tally ERP | Tally XML Gateway | Inventory levels, ledger entries, vouchers |
| Zoho Books | REST API | Invoices, purchase orders, payments |
| Busy Accounting | ODBC/COM bridge | Stock, parties, transactions |
| WhatsApp Business | Meta Cloud API | Inbound/outbound messaging |
| GST Portal | NIC GST API | GSTR-1, GSTR-3B filing data |
| Delhivery | REST API | Shipment booking, tracking |
| Shiprocket | REST API | Multi-carrier logistics |
| IndiaMART | Seller API | Supplier discovery, quote requests |
| Razorpay | REST API | Payment collection, UPI |

**B. MCP Servers (Model Context Protocol)**

We expose our own MCP server that the agent uses internally to interact with business data. This is the "Software for Agents" architecture YC is calling for.

Our MCP server exposes tools like:
```
get_inventory_levels(warehouse_id, sku_filter)
create_purchase_order(supplier_id, items, delivery_date)
get_outstanding_receivables(party_name, days_overdue)
send_payment_reminder(party_id, message_template)
book_shipment(from_warehouse, to_location, weight_kg)
get_gst_liability(month, year)
```

**C. WhatsApp-Based Data Collection (for businesses with no software)**

For businesses running purely on WhatsApp and notebooks:
- Owner sends photos of handwritten stock registers — our vision model (Claude) reads and digitizes them
- Owner sends voice notes describing transactions — transcribed and logged
- We build their digital inventory from scratch over the first 2 weeks

### 3.5 Data Layer — What We Store and Where

**PostgreSQL (Primary Database)**
- Business profiles and configurations
- Inventory master data
- Supplier and customer master
- Transaction history
- Agent action logs
- Permission rules

**Redis (Cache and Session)**
- Active conversation sessions
- Real-time inventory snapshots
- Rate-limited API call queues

**S3-Compatible Object Storage (Backblaze B2 — cost-effective)**
- Invoice images uploaded by owners
- Scanned documents
- Audit log archives

**Data Residency:**
All data stored in India (Mumbai region). This is non-negotiable for SME customers and will become a regulatory requirement.

### 3.6 Execution Layer — What the Agent Actually Does

The agent can execute the following categories of actions autonomously:

**Inventory Management**
- Monitor stock levels against reorder points set by owner
- Trigger purchase orders when thresholds are breached
- Reconcile physical counts against system records (when owner sends photos)

**Supplier Management**
- Send RFQ (Request for Quotation) emails/WhatsApps to suppliers
- Compare quotes and recommend best option
- Raise POs and track acknowledgements
- Follow up on delayed deliveries

**Customer & Sales Management**
- Send payment reminders for outstanding invoices
- Generate proforma invoices
- Track order status and update customers

**Compliance & Accounts**
- Prepare GST summary reports
- Flag transactions that need manual review before filing
- Generate P&L summaries in plain language ("This month your profit was ₹2.3 lakh, down from ₹2.8 lakh last month because raw material cost went up 8%")

**Logistics**
- Book shipments via Delhivery/Shiprocket based on best rate
- Track in-transit inventory
- Flag delays and alert owner

---

## 4. TECHNOLOGY STACK — COMPLETE LIST

| Layer | Technology | Why |
|-------|-----------|-----|
| LLM | Claude claude-sonnet-4-6 (Anthropic) | Best reasoning, Hindi support, tool use |
| Agent Framework | LangGraph | Multi-step workflows, checkpointing |
| Backend API | FastAPI (Python) | Fast, async, easy LLM integration |
| Database | PostgreSQL 16 | Reliable, ACID compliant, JSON support |
| Cache/Sessions | Redis 7 | Sub-millisecond session reads |
| Object Storage | Backblaze B2 | 75% cheaper than S3, S3-compatible API |
| Message Queue | RabbitMQ | Async task execution, retry logic |
| WhatsApp | Meta Cloud API | Official, scalable, no per-message infra cost |
| Hosting | AWS Mumbai (ap-south-1) | Low latency India, compliance |
| Containers | Docker + ECS Fargate | No server management, auto-scaling |
| CI/CD | GitHub Actions | Simple, integrated with our repo |
| Monitoring | Grafana + Prometheus | Real-time agent performance tracking |
| Error Tracking | Sentry | Catches agent failures before owner notices |
| MCP Protocol | Anthropic MCP SDK | Agent tool interface standard |

---

## 5. GO-TO-MARKET — FIRST CUSTOMERS

### Target Segment (Wedge)

**Textile and garment distributors in Gujarat (Surat, Ahmedabad)**

Why:
- Surat alone has 65,000+ textile trading businesses
- They universally run on WhatsApp + Tally + phone calls
- High transaction volume (daily POs, multiple suppliers)
- Pain is acute and immediate
- Community-driven — one success story spreads fast

**Secondary Segment (Month 3+):**
Pharma stockists and distributors in Maharashtra

### Pricing Model

Not per-user SaaS. **Per-business, outcome-based:**

| Plan | Price/Month | Included |
|------|-------------|---------|
| Starter | ₹8,000/month | Up to 500 agent actions, 2 warehouse locations, WhatsApp + Web |
| Growth | ₹18,000/month | Up to 2,000 agent actions, 5 locations, GST filing prep, priority support |
| Scale | ₹35,000/month | Unlimited actions, unlimited locations, custom integrations, dedicated onboarding |

Comparison: SAP Business One costs ₹4,000–₹6,000/user/month. A 5-user SME pays ₹20,000–₹30,000/month for SAP — just for the license, before any implementation cost.

We come in at ₹8,000/month and actually do the work.

### Onboarding Process

**Week 1:** Connect to existing Tally/Zoho/Busy instance. Agent reads historical data and builds business context. Owner answers 15 questions about their operations (reorder points, supplier preferences, approval thresholds).

**Week 2:** Agent runs in "shadow mode" — takes actions but shows them to owner for review before executing. Owner trains the agent by approving/rejecting suggestions.

**Week 3 onwards:** Agent runs semi-autonomously. Owner receives a daily morning briefing on WhatsApp and intervenes only when needed.

---

## 6. QUESTIONS FIRST IMPLEMENTERS WILL ASK — AND OUR ANSWERS

### 6.1 Data & Security

**Q: Where is my business data stored? Can you see my sales and customer list?**

A: All your data is stored in AWS servers located in Mumbai, India. We do not sell your data to anyone. Your supplier list, customer list, pricing, and transaction history are encrypted at rest (AES-256) and in transit (TLS 1.3). Our team can access data only for debugging with your explicit permission, and every access is logged. You can request a full export or deletion of your data at any time.

**Q: What if your AI makes a wrong decision — like ordering too much stock or sending a wrong amount to a supplier?**

A: The agent never moves money or places orders above your defined threshold without your confirmation. For actions above ₹50,000 (or whatever limit you set), it will always message you first and wait for a "yes." Every action is logged and reversible where possible. If an error happens, we have a 4-hour response SLA to help you correct it manually.

**Q: Is my GST number and financial data safe?**

A: Yes. We are SOC 2 compliant (in progress) and follow RBI data localization guidelines. Your GSTIN and financial data never leave Indian servers. We do not share this with third parties.

**Q: What happens if I want to stop using your service? Can I get my data back?**

A: Yes. You own your data. On cancellation, we provide a full export in CSV/Excel format within 48 hours. We do not hold your data hostage.

---

### 6.2 Integration & Setup

**Q: We use Tally for everything. Will it work with Tally?**

A: Yes. Tally has a built-in XML data export feature (Tally XML Gateway). We connect to this without installing anything unusual on your Tally machine. We need your Tally server to be accessible on your local network during sync windows (we recommend 3 syncs per day). Setup takes approximately 2 hours with our onboarding team.

**Q: We don't use any software — just WhatsApp and notebooks. Can we still use this?**

A: Yes, this is exactly who we are built for. In the first two weeks, you send us photos of your current stock registers and supplier list. Our system digitizes them. From week 3, you manage everything through WhatsApp conversations with the agent. We build your digital system from scratch.

**Q: What if our supplier doesn't use email or digital systems? We call them on the phone.**

A: The agent can draft the message for you and you send it from your own WhatsApp — so it comes from you personally, not from a system. Over time, as you add supplier WhatsApp numbers, the agent can message them directly on your behalf with your pre-approval.

**Q: Do we need a computer or can we use our phone only?**

A: Phone only is completely fine. WhatsApp is our primary interface. You need nothing else.

**Q: How long does setup take?**

A: Initial connection and data import: 1–2 days. Shadow mode (agent shows you what it would do): 7–10 days. Full autonomous operation: 2–3 weeks. Compare this to SAP which takes 12–18 months.

**Q: What if we have multiple branches in different cities?**

A: Supported from day one. Each warehouse/branch is a separate location in our system. The agent tracks inventory across all locations and can suggest inter-branch transfers when one location is overstocked and another is running low.

---

### 6.3 The Agent & How It Works

**Q: Is this ChatGPT? We have tried ChatGPT and it doesn't know our business.**

A: No. ChatGPT is a general assistant that knows nothing about your business. Our agent is connected to your actual inventory, your actual supplier list, your actual transaction history. When it tells you your Cotton Yarn stock is low, it has read your Tally data from this morning. When it recommends a supplier, it knows which supplier gave you the best rate last quarter.

**Q: Will the agent make mistakes? What is the error rate?**

A: The agent makes mistakes like any new employee does in the first few weeks — which is why we run a shadow mode period where you review everything before it executes. Over time, as it learns your preferences and business rules, error rates drop significantly. All mistakes are logged. We track agent accuracy per customer and flag regression.

**Q: Can the agent talk in Hindi?**

A: Yes. You can switch between Hindi and English mid-conversation. The agent responds in whatever language you use. Hinglish (mixing both) also works perfectly.

**Q: What if I ask it something it doesn't know?**

A: It will tell you honestly that it does not have that information and suggest where to find it. It does not make up data. If it cannot access a system (e.g., Tally is offline), it will tell you and retry automatically when connection is restored.

**Q: Who is responsible if the agent sends a wrong PO to a supplier?**

A: Any PO above your defined threshold requires your explicit confirmation before sending. For pre-authorized routine reorders, if the agent makes an error (e.g., wrong quantity), we will assist you in contacting the supplier and correcting the order. We maintain liability coverage for agent-caused errors (details in our service agreement).

---

### 6.4 Business & Commercial

**Q: What is your company? How long have you been in business?**

A: We are an early-stage startup. We are being transparent with you — you are among our first customers. In exchange for being an early adopter, you get: 50% discounted pricing locked in for 12 months, direct access to our founders for any issue, and your feedback shapes what we build next. We are funded/bootstrapped and committed to this for the long term.

**Q: What if you shut down? What happens to our data and operations?**

A: We maintain a data escrow — a full backup of your data that can be handed to you at any point. If we ever shut down (which we do not plan to), we commit to 90 days notice and full data export. Your operations will not stop overnight.

**Q: Can we get a trial before paying?**

A: Yes. We offer a 30-day free trial with full functionality. No credit card required. We connect to your Tally, run in shadow mode for 2 weeks, and you evaluate whether the agent is saving you time and money. Only then do you pay.

**Q: What is your support like? Who do we call if something goes wrong?**

A: Every customer gets a WhatsApp number for our support team. Response time: under 4 hours on business days, under 8 hours on weekends. For Scale plan customers: under 1 hour, 7 days. You will also have a dedicated onboarding manager for the first 30 days.

**Q: Do you integrate with [specific software we use]?**

A: Our current integrations are Tally, Zoho Books, Busy, Delhivery, Shiprocket, Razorpay, and IndiaMART. If you use something else, tell us. If 3 or more of our customers use the same software, we build that integration within 45 days. For Scale plan customers, we build custom integrations on request within 60 days.

---

### 6.5 The Hard Questions

**Q: Why should I trust an AI with my business operations?**

A: You should not trust it blindly. That is why we start with shadow mode. You watch what it does for 2 weeks. You set the thresholds. You define what it can do autonomously. Think of it as a very capable operations manager on probation — you verify their work before giving them full authority.

**Q: My accountant/manager will lose their job because of this. I cannot do that.**

A: Our agent handles repetitive, low-value tasks — following up on payments, checking stock, filing standard reports. Your accountant's real value is in tax planning, audit preparation, and financial advice. Our agent frees them to do that work instead of spending 4 hours a day on data entry. In practice, businesses that adopt us do not fire their accountant — they redirect them to higher-value work.

**Q: We already tried software. It failed. Why will this be different?**

A: Traditional software requires you to change how you work to fit the software. We fit into how you already work — WhatsApp, phone calls, your existing Tally. We do not ask you to learn a new system. The agent learns your system.

---

## 7. WHAT WE ARE NOT BUILDING (YET)

- No mobile app (Phase 2)
- No desktop software
- No hardware (barcode scanners, POS devices)
- No e-commerce storefront
- No B2C features
- No payroll or HR management
- No financing or BNPL

---

## 8. ROADMAP

### Phase 1 — Foundation (Month 1–3)
- WhatsApp interface live
- Tally and Zoho Books integration
- Inventory monitoring and reorder alerts
- Purchase order creation with supplier WhatsApp
- 5 pilot customers in Surat textile sector

### Phase 2 — Expansion (Month 4–6)
- GST filing preparation
- Payment reminder automation
- Delhivery/Shiprocket logistics booking
- Busy accounting integration
- Voice input in Hindi
- 25 paying customers

### Phase 3 — Scale (Month 7–12)
- Multi-language support (Gujarati, Marathi)
- Pharma distributor vertical launch
- Agent-to-agent supplier network (two businesses on our platform can transact autonomously)
- IndiaMART supplier discovery integration
- YC application / Series A fundraise

---

## 9. WHY WE WIN

SAP cannot move fast — they have 30,000 enterprise customers depending on stability.
Oracle cannot go downmarket — their sales motion requires 6-figure deals.
Zoho/Busy are tools — they require humans to operate them.

We are none of these things.

We are the first company that talks to Indian SME business owners in their language, connects to their existing systems, and does the work — not just shows the data.

**The category we are creating: Autonomous Business Operations for the Indian Middle Market.**

No one owns this yet.

---

*Document maintained by founding team. Update on every major architectural or commercial decision.*
*Last updated: May 2026*
