# CHRO Program

A comprehensive Chief Human Resources Officer (CHRO) management system built in Python. This program provides tools for managing the full spectrum of HR operations including employee management, recruitment, performance reviews, compensation & benefits, training & development, and HR analytics.

## Features

- **Employee Management** - Add, update, search, and manage employee records
- **Recruitment Tracking** - Track job postings, candidates, and hiring pipelines
- **Performance Reviews** - Create and manage performance review cycles
- **Compensation & Benefits** - Manage salary structures, raises, and benefits enrollment
- **Training & Development** - Track training programs, certifications, and employee development plans
- **HR Analytics** - Generate reports on headcount, turnover, compensation, and more

## Project Structure

```
chro_program/
├── models/          # Data models (Employee, Department, Position, etc.)
├── modules/         # Feature modules (recruitment, performance, etc.)
├── utils/           # Utility functions (storage, reporting)
├── main.py          # CLI entry point
tests/               # Unit tests
```

## Getting Started

### Prerequisites

- Python 3.8+

### Installation

```bash
pip install -r requirements.txt
```

### Running the Program

```bash
python -m chro_program.main
```

## Usage

The program provides an interactive CLI menu to navigate between HR modules:

1. Employee Management
2. Recruitment Tracking
3. Performance Reviews
4. Compensation & Benefits
5. Training & Development
6. HR Analytics & Reports
