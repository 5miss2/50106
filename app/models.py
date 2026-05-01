from datetime import datetime
from app import db

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100))
    address = db.Column(db.String(200))
    wedding_date = db.Column(db.Date)
    wedding_venue = db.Column(db.String(200))
    guest_count = db.Column(db.Integer)
    budget = db.Column(db.Float)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    demands = db.relationship('Demand', backref='customer', lazy=True)
    plans = db.relationship('Plan', backref='customer', lazy=True)
    contracts = db.relationship('Contract', backref='customer', lazy=True)
    tasks = db.relationship('Task', backref='customer', lazy=True)
    payments = db.relationship('Payment', backref='customer', lazy=True)
    
    def __repr__(self):
        return f'<Customer {self.name}>'

class Demand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    wedding_style = db.Column(db.String(100))
    color_theme = db.Column(db.String(100))
    ceremony_location = db.Column(db.String(200))
    reception_location = db.Column(db.String(200))
    photography_style = db.Column(db.String(100))
    music_preferences = db.Column(db.Text)
    catering_requirements = db.Column(db.Text)
    special_requests = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Demand {self.id} - Customer {self.customer_id}>'

class Plan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    plan_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    ceremony_details = db.Column(db.Text)
    reception_details = db.Column(db.Text)
    photography_details = db.Column(db.Text)
    music_details = db.Column(db.Text)
    catering_details = db.Column(db.Text)
    decoration_details = db.Column(db.Text)
    transportation_details = db.Column(db.Text)
    other_services = db.Column(db.Text)
    total_price = db.Column(db.Float, nullable=False)
    discount = db.Column(db.Float, default=0)
    final_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='draft')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Plan {self.plan_name} - Customer {self.customer_id}>'

class Contract(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('plan.id'))
    contract_number = db.Column(db.String(50), unique=True, nullable=False)
    signing_date = db.Column(db.Date)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    total_amount = db.Column(db.Float, nullable=False)
    deposit_amount = db.Column(db.Float, default=0)
    payment_terms = db.Column(db.Text)
    terms_and_conditions = db.Column(db.Text)
    special_agreements = db.Column(db.Text)
    customer_signature = db.Column(db.Boolean, default=False)
    company_signature = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='draft')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    plan = db.relationship('Plan', backref='contracts', lazy=True)
    
    def __repr__(self):
        return f'<Contract {self.contract_number}>'

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    contract_id = db.Column(db.Integer, db.ForeignKey('contract.id'))
    milestone_id = db.Column(db.Integer, db.ForeignKey('milestone.id'))
    task_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    assigned_to = db.Column(db.String(100))
    priority = db.Column(db.String(20), default='medium')
    start_date = db.Column(db.Date)
    due_date = db.Column(db.Date)
    completed_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='pending')
    progress = db.Column(db.Integer, default=0)
    estimated_cost = db.Column(db.Float, default=0)
    actual_cost = db.Column(db.Float, default=0)
    dependencies = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    contract = db.relationship('Contract', backref='tasks', lazy=True)
    milestone = db.relationship('Milestone', backref='tasks', lazy=True)
    progress_updates = db.relationship('Progress', backref='task', lazy=True)
    communications = db.relationship('Communication', backref='task', lazy=True)
    
    def __repr__(self):
        return f'<Task {self.task_name}>'

class Milestone(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    contract_id = db.Column(db.Integer, db.ForeignKey('contract.id'))
    milestone_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    stage = db.Column(db.String(50))
    milestone_date = db.Column(db.Date)
    target_date = db.Column(db.Date)
    completed_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='pending')
    importance = db.Column(db.String(20), default='medium')
    is_reminder_enabled = db.Column(db.Boolean, default=True)
    reminder_days_before = db.Column(db.Integer, default=3)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    customer = db.relationship('Customer', backref='milestones', lazy=True)
    contract = db.relationship('Contract', backref='milestones', lazy=True)
    
    def __repr__(self):
        return f'<Milestone {self.milestone_name}>'

class Communication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'))
    contract_id = db.Column(db.Integer, db.ForeignKey('contract.id'))
    communication_type = db.Column(db.String(50))
    subject = db.Column(db.String(200))
    content = db.Column(db.Text)
    sender = db.Column(db.String(100))
    receiver = db.Column(db.String(100))
    communication_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_important = db.Column(db.Boolean, default=False)
    attachments = db.Column(db.Text)
    related_changes = db.Column(db.Text)
    next_follow_up = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    customer = db.relationship('Customer', backref='communications', lazy=True)
    contract = db.relationship('Contract', backref='communications', lazy=True)
    
    def __repr__(self):
        return f'<Communication {self.subject}>'

class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    update_date = db.Column(db.DateTime, default=datetime.utcnow)
    progress_percentage = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20))
    description = db.Column(db.Text)
    work_done = db.Column(db.Text)
    issues_encountered = db.Column(db.Text)
    solutions = db.Column(db.Text)
    risks = db.Column(db.Text)
    mitigation_measures = db.Column(db.Text)
    next_steps = db.Column(db.Text)
    resources_used = db.Column(db.Text)
    time_spent_hours = db.Column(db.Float, default=0)
    cost_incurred = db.Column(db.Float, default=0)
    updated_by = db.Column(db.String(100))
    verified_by = db.Column(db.String(100))
    verification_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Progress {self.id} - Task {self.task_id}>'

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    contract_id = db.Column(db.Integer, db.ForeignKey('contract.id'))
    payment_number = db.Column(db.String(50), unique=True, nullable=False)
    payment_type = db.Column(db.String(50))
    payment_date = db.Column(db.Date)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50))
    reference_number = db.Column(db.String(100))
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    contract = db.relationship('Contract', backref='payments', lazy=True)
    
    def __repr__(self):
        return f'<Payment {self.payment_number}>'
