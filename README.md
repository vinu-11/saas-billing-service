# SaaS Billing Service

A backend application for managing SaaS customers, subscription plans, usage metering, and invoice generation.

## 🚀 Overview

The SaaS Billing Service manages the complete billing lifecycle of a SaaS application:

Customer → Plan → Subscription → Usage → Invoice

The application provides REST APIs for customer management, plan management, subscription lifecycle management, usage tracking, and invoice generation.

It also implements important backend concepts such as idempotency, database constraints, transaction handling, authentication, authorization, pagination, filtering, and billing calculations.

---

## ✨ Features

- Customer management
- Subscription plan management
- Subscription lifecycle management
- Usage metering
- Idempotent usage recording
- Usage-based billing
- Invoice generation
- Duplicate invoice prevention
- JWT authentication
- Role-based authorization
- User approval
- PostgreSQL database
- Database migrations using Alembic
- Request validation using Pydantic
- RESTful API architecture
- Pagination and filtering
- Automated testing using Pytest
- Swagger/OpenAPI documentation
- Health check endpoint

---

## 🛠️ Tech Stack

- **Python**
- **FastAPI**
- **PostgreSQL**
- **SQLAlchemy**
- **Alembic**
- **Pydantic**
- **JWT**
- **Passlib / Bcrypt**
- **Pytest**
- **Swagger / OpenAPI**

---

## 🏗️ Architecture

The application follows a layered architecture:

```text
Client
   ↓
API / Router
   ↓
Schema Validation
   ↓
Service Layer
   ↓
Repository Layer
   ↓
SQLAlchemy ORM
   ↓
PostgreSQL
