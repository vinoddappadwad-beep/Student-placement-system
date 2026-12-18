CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    department TEXT NOT NULL,
    cgpa REAL DEFAULT 0.0,
    role TEXT DEFAULT 'student',
    placement_status TEXT DEFAULT 'Not Placed'
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    job_role TEXT NOT NULL,
    package_lpa REAL NOT NULL,
    min_cgpa REAL DEFAULT 0.0,
    location TEXT NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    job_id INTEGER NOT NULL,
    status TEXT DEFAULT 'Applied',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (job_id) REFERENCES jobs (id),
    UNIQUE(user_id, job_id)
);

INSERT OR IGNORE INTO jobs (id, company_name, job_role, package_lpa, min_cgpa, location, description) VALUES
(1, 'TCS', 'Software Engineer', 3.6, 6.0, 'Pune / Mumbai', 'Entry-level software development and IT services role.'),
(2, 'Infosys', 'Systems Engineer', 4.0, 6.5, 'Bengaluru / Pune', 'Full-stack development and cloud support.'),
(3, 'Wipro', 'Project Engineer', 3.5, 6.0, 'Hyderabad', 'Application maintenance and testing.'),
(4, 'Accenture', 'Application Development Analyst', 4.5, 6.8, 'Pune', 'Enterprise application design and development.');