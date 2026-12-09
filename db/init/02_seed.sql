-- Sample data (fictional company and people)

INSERT INTO employees (employee_id, full_name, department, job_title, manager_id, location, work_email, date_joined, personal_email, phone, home_address) VALUES
('E101','Ananya Rao',     'Engineering','Engineering Manager',  NULL,  'Bengaluru','ananya.rao@acmecorp.example',     '2019-04-01','ananya.r88@gmail.com',  '+91 98450 11223','12 MG Road, Bengaluru'),
('E102','Rohan Mehta',    'Engineering','Software Engineer',    'E101','Bengaluru','rohan.mehta@acmecorp.example',    '2022-07-11','rohanm.dev@gmail.com',  '+91 99001 44556','45 HSR Layout, Bengaluru'),
('E103','Priya Nair',     'Engineering','QA Engineer',          'E101','Pune',     'priya.nair@acmecorp.example',     '2023-02-06','priya.nair92@yahoo.com','+91 98220 77889','8 Baner Road, Pune'),
('E104','Arjun Singh',    'Sales',      'Account Executive',    'E106','Delhi',    'arjun.singh@acmecorp.example',    '2021-09-20','arjun.s@outlook.com',   '+91 98100 33445','22 Saket, New Delhi'),
('E105','Meera Iyer',     'HR',         'HR Business Partner',  NULL,  'Mumbai',   'meera.iyer@acmecorp.example',     '2018-01-15','meera.iyer@gmail.com',  '+91 98200 55667','3 Bandra West, Mumbai'),
('E106','Kabir Khan',     'Sales',      'Sales Manager',        NULL,  'Delhi',    'kabir.khan@acmecorp.example',     '2017-06-05','kabir.k@gmail.com',     '+91 98110 99887','10 Vasant Kunj, New Delhi'),
('E107','Sara Thomas',    'Finance',    'Financial Analyst',    'E108','Mumbai',   'sara.thomas@acmecorp.example',    '2024-03-04','sara.t@gmail.com',      '+91 99200 12121','5 Powai, Mumbai'),
('E108','Vikram Joshi',   'Finance',    'Finance Manager',      NULL,  'Mumbai',   'vikram.joshi@acmecorp.example',   '2016-11-21','vikram.j@gmail.com',    '+91 98190 34343','19 Andheri East, Mumbai'),
('E109','Neha Gupta',     'IT',         'IT Support Engineer',  'E110','Bengaluru','neha.gupta@acmecorp.example',     '2025-08-18','neha.g@gmail.com',      '+91 99860 56565','7 Whitefield, Bengaluru'),
('E110','Daniel Fernandes','IT',        'IT Manager',           NULL,  'Bengaluru','daniel.fernandes@acmecorp.example','2015-05-11','dan.fern@gmail.com',    '+91 98860 78787','2 Indiranagar, Bengaluru');

INSERT INTO leave_balances (employee_id, year, leave_type, entitled_days, carried_forward, used_days) VALUES
('E101',2026,'annual',18,6,15), ('E101',2026,'sick',10,0,1),  ('E101',2026,'casual',6,0,4),
('E102',2026,'annual',18,3,9),  ('E102',2026,'sick',10,0,2),  ('E102',2026,'casual',6,0,1),
('E103',2026,'annual',18,0,12), ('E103',2026,'sick',10,0,5),  ('E103',2026,'casual',6,0,6),
('E104',2026,'annual',18,4,20), ('E104',2026,'sick',10,0,0),  ('E104',2026,'casual',6,0,2),
('E105',2026,'annual',18,6,10), ('E105',2026,'sick',10,0,3),  ('E105',2026,'casual',6,0,3),
('E106',2026,'annual',18,2,18), ('E106',2026,'sick',10,0,1),  ('E106',2026,'casual',6,0,5),
('E107',2026,'annual',18,0,6),  ('E107',2026,'sick',10,0,4),  ('E107',2026,'casual',6,0,2),
('E108',2026,'annual',18,5,11), ('E108',2026,'sick',10,0,0),  ('E108',2026,'casual',6,0,1),
('E109',2026,'annual',18,0,2),  ('E109',2026,'sick',10,0,1),  ('E109',2026,'casual',6,0,0),
('E110',2026,'annual',18,6,14), ('E110',2026,'sick',10,0,2),  ('E110',2026,'casual',6,0,3);

INSERT INTO it_tickets (ticket_id, employee_id, category, title, priority, status, created_at, updated_at) VALUES
('T-1001','E104','Hardware','Laptop battery drains fast',            'P3','resolved',   '2026-10-02','2026-10-06'),
('T-1002','E102','Access',  'Access to production logs',             'P3','closed',     '2026-10-14','2026-10-16'),
('T-1003','E104','Network', 'VPN disconnects every 20 minutes',      'P3','in_progress','2026-11-25','2026-12-08'),
('T-1004','E103','Software','Install Postman',                       'P4','resolved',   '2026-11-02','2026-11-04'),
('T-1005','E107','Account', 'Locked out after password change',      'P2','resolved',   '2026-11-30','2026-11-30'),
('T-1006','E109','Security','Suspicious email with invoice attachment','P1','closed',   '2026-12-01','2026-12-01'),
('T-1007','E104','Hardware','Request for second monitor',            'P4','open',       '2026-12-07','2026-12-07'),
('T-1008','E102','Software','IDE licence renewal',                   'P4','open',       '2026-12-09','2026-12-09');

INSERT INTO it_assets (asset_tag, employee_id, asset_type, model, assigned_on) VALUES
('LAP-0412','E102','Laptop', 'Dell Latitude 7450','2022-07-11'),
('LAP-0377','E104','Laptop', 'Lenovo ThinkPad T14','2021-09-20'),
('MON-0120','E104','Monitor','Dell P2423',        '2023-01-10'),
('LAP-0501','E107','Laptop', 'Dell Latitude 5450','2024-03-04'),
('LAP-0520','E109','Laptop', 'Lenovo ThinkPad E14','2025-08-18');
