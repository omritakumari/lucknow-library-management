\# System Architecture and Database Design



\## 1. Application Architecture



The application is organized into independent Django applications:



| Application | Responsibility |

|---|---|

| `branches` | Library branch information |

| `books` | Authors, categories, books, and physical copies |

| `members` | Members, membership plans, memberships, and renewals |

| `circulation` | Loans, reservations, fines, and fine payments |

| `dashboard` | Dashboard statistics and summaries |

| `reports` | Inventory, circulation, and fine reports |



The `domain/fine\_strategies` package separates fine-calculation strategy logic from Django views and models.



\## 2. Entity Relationship Diagram



```mermaid

erDiagram

&#x20;   BRANCH ||--o{ BOOK\_COPY : stores

&#x20;   BRANCH ||--o{ MEMBER : registers

&#x20;   BRANCH ||--o{ MEMBERSHIP : manages

&#x20;   BRANCH ||--o{ LOAN : handles

&#x20;   BRANCH ||--o{ RESERVATION : receives



&#x20;   AUTHOR o|--o{ BOOK : writes

&#x20;   CATEGORY ||--o{ BOOK : categorizes

&#x20;   BOOK ||--o{ BOOK\_COPY : contains

&#x20;   BOOK ||--o{ RESERVATION : reserved\_for



&#x20;   MEMBER ||--o{ MEMBERSHIP : holds

&#x20;   MEMBERSHIP\_PLAN ||--o{ MEMBERSHIP : defines

&#x20;   MEMBERSHIP ||--o{ MEMBERSHIP\_RENEWAL : records



&#x20;   MEMBER ||--o{ LOAN : borrows

&#x20;   MEMBERSHIP ||--o{ LOAN : authorizes

&#x20;   BOOK\_COPY ||--o{ LOAN : loan\_history



&#x20;   MEMBER ||--o{ RESERVATION : places

&#x20;   BOOK\_COPY o|--o{ RESERVATION : allocated\_copy



&#x20;   LOAN ||--o| FINE : generates

&#x20;   MEMBER ||--o{ FINE : receives

&#x20;   FINE ||--o{ FINE\_PAYMENT : has



&#x20;   BRANCH {

&#x20;       bigint id PK

&#x20;       string branch\_code UK

&#x20;       string name

&#x20;       string address

&#x20;       string city

&#x20;       boolean is\_active

&#x20;   }



&#x20;   AUTHOR {

&#x20;       bigint id PK

&#x20;       string name UK

&#x20;       text biography

&#x20;   }



&#x20;   CATEGORY {

&#x20;       bigint id PK

&#x20;       string name UK

&#x20;       text description

&#x20;   }



&#x20;   BOOK {

&#x20;       bigint id PK

&#x20;       string isbn UK

&#x20;       string title

&#x20;       bigint author\_ref FK

&#x20;       bigint category\_id FK

&#x20;       string publisher

&#x20;       int publication\_year

&#x20;       boolean is\_active

&#x20;   }



&#x20;   BOOK\_COPY {

&#x20;       bigint id PK

&#x20;       bigint book\_id FK

&#x20;       bigint branch\_id FK

&#x20;       string accession\_number UK

&#x20;       string barcode UK

&#x20;       string status

&#x20;       string shelf\_location

&#x20;   }



&#x20;   MEMBER {

&#x20;       bigint id PK

&#x20;       string member\_code UK

&#x20;       string full\_name

&#x20;       string email

&#x20;       string phone

&#x20;       bigint registration\_branch\_id FK

&#x20;       string status

&#x20;   }



&#x20;   MEMBERSHIP\_PLAN {

&#x20;       bigint id PK

&#x20;       string name UK

&#x20;       decimal membership\_fee

&#x20;       int duration\_days

&#x20;       int max\_books\_allowed

&#x20;       int loan\_period\_days

&#x20;       decimal fine\_cap

&#x20;   }



&#x20;   MEMBERSHIP {

&#x20;       bigint id PK

&#x20;       string membership\_number UK

&#x20;       bigint member\_id FK

&#x20;       bigint plan\_id FK

&#x20;       bigint branch\_id FK

&#x20;       date start\_date

&#x20;       date end\_date

&#x20;       string status

&#x20;       decimal amount\_paid

&#x20;   }



&#x20;   MEMBERSHIP\_RENEWAL {

&#x20;       bigint id PK

&#x20;       bigint membership\_id FK

&#x20;       date previous\_end\_date

&#x20;       date new\_start\_date

&#x20;       date new\_end\_date

&#x20;       decimal amount\_paid

&#x20;   }



&#x20;   LOAN {

&#x20;       bigint id PK

&#x20;       string loan\_number UK

&#x20;       bigint member\_id FK

&#x20;       bigint membership\_id FK

&#x20;       bigint book\_copy\_id FK

&#x20;       bigint branch\_id FK

&#x20;       date issue\_date

&#x20;       date due\_date

&#x20;       date return\_date

&#x20;       string status

&#x20;   }



&#x20;   RESERVATION {

&#x20;       bigint id PK

&#x20;       bigint book\_id FK

&#x20;       bigint member\_id FK

&#x20;       bigint branch\_id FK

&#x20;       bigint reserved\_copy\_id FK

&#x20;       string status

&#x20;       datetime requested\_at

&#x20;       datetime expires\_at

&#x20;   }



&#x20;   FINE {

&#x20;       bigint id PK

&#x20;       bigint loan\_id FK UK

&#x20;       bigint member\_id FK

&#x20;       int days\_overdue

&#x20;       decimal total\_amount

&#x20;       decimal paid\_amount

&#x20;       string status

&#x20;   }



&#x20;   FINE\_PAYMENT {

&#x20;       bigint id PK

&#x20;       bigint fine\_id FK

&#x20;       decimal amount

&#x20;       string payment\_method

&#x20;       string transaction\_reference

&#x20;       datetime payment\_date

&#x20;   }

```



\## 3. Additional Circulation Configuration Models



\### LibraryHoliday



Stores library holiday dates and whether each holiday is active. Fine calculation can use this information when configured to exclude holidays.



\### FineConfiguration



Stores fine calculation settings such as:



\- Daily fine amount.

\- Grace period.

\- Whether holidays are excluded.

\- Active configuration status.



\## 4. Important Database Constraints



The models use database constraints and validation to protect data integrity.



Examples include:



\- Unique branch codes and names.

\- Unique book ISBN values when supplied.

\- Unique member codes.

\- Unique membership numbers.

\- Unique book accession numbers and barcodes.

\- Membership end date cannot precede its start date.

\- Fine amounts cannot be negative.

\- Fine payment amounts must be greater than zero.

\- A fine is associated with one loan through a one-to-one relationship.



\## 5. Business Logic Organization



```text

apps/

├── books/

│   └── services/

│       └── book\_service.py

│

├── members/

│   ├── factories/

│   │   └── membership\_policy\_factory.py

│   └── services/

│       ├── member\_service.py

│       └── membership\_service.py

│

├── circulation/

│   └── services/

│       ├── loan\_service.py

│       ├── reservation\_service.py

│       ├── fine\_service.py

│       └── payment\_service.py

│

├── dashboard/

│   └── services/

│       └── dashboard\_service.py

│

└── reports/

&#x20;   └── services/

&#x20;       └── report\_service.py



domain/

└── fine\_strategies/

&#x20;   ├── base.py

&#x20;   └── standard.py

```



\## 6. Database Relationship Notes



\- A book can have multiple physical copies.

\- A physical copy belongs to one branch and one book.

\- A member can have multiple membership records over time.

\- A membership can have multiple renewal records.

\- A member can have multiple loans and reservations.

\- A loan refers to a specific physical book copy.

\- A reservation can optionally be allocated a physical copy.

\- A loan can generate at most one fine.

\- A fine can have multiple payment records.



