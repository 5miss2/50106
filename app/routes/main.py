from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, render_template
from app import db
from app.models import Customer, Demand, Plan, Contract, Task, Progress, Payment, Milestone, Communication

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/api/customers', methods=['GET'])
def get_customers():
    customers = Customer.query.all()
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'phone': c.phone,
        'email': c.email,
        'wedding_date': c.wedding_date.isoformat() if c.wedding_date else None,
        'budget': c.budget,
        'status': 'active'
    } for c in customers])

@main.route('/api/customers', methods=['POST'])
def create_customer():
    data = request.json
    customer = Customer(
        name=data.get('name'),
        phone=data.get('phone'),
        email=data.get('email'),
        address=data.get('address'),
        wedding_date=datetime.strptime(data.get('wedding_date'), '%Y-%m-%d').date() if data.get('wedding_date') else None,
        wedding_venue=data.get('wedding_venue'),
        guest_count=data.get('guest_count'),
        budget=data.get('budget'),
        notes=data.get('notes')
    )
    db.session.add(customer)
    db.session.commit()
    return jsonify({'message': 'Customer created successfully', 'id': customer.id}), 201

@main.route('/api/customers/<int:id>', methods=['GET'])
def get_customer(id):
    customer = Customer.query.get_or_404(id)
    return jsonify({
        'id': customer.id,
        'name': customer.name,
        'phone': customer.phone,
        'email': customer.email,
        'address': customer.address,
        'wedding_date': customer.wedding_date.isoformat() if customer.wedding_date else None,
        'wedding_venue': customer.wedding_venue,
        'guest_count': customer.guest_count,
        'budget': customer.budget,
        'notes': customer.notes
    })

@main.route('/api/customers/<int:id>', methods=['PUT'])
def update_customer(id):
    customer = Customer.query.get_or_404(id)
    data = request.json
    
    customer.name = data.get('name', customer.name)
    customer.phone = data.get('phone', customer.phone)
    customer.email = data.get('email', customer.email)
    customer.address = data.get('address', customer.address)
    if data.get('wedding_date'):
        customer.wedding_date = datetime.strptime(data.get('wedding_date'), '%Y-%m-%d').date()
    customer.wedding_venue = data.get('wedding_venue', customer.wedding_venue)
    customer.guest_count = data.get('guest_count', customer.guest_count)
    customer.budget = data.get('budget', customer.budget)
    customer.notes = data.get('notes', customer.notes)
    
    db.session.commit()
    return jsonify({'message': 'Customer updated successfully'})

@main.route('/api/customers/<int:id>', methods=['DELETE'])
def delete_customer(id):
    customer = Customer.query.get_or_404(id)
    db.session.delete(customer)
    db.session.commit()
    return jsonify({'message': 'Customer deleted successfully'})

@main.route('/api/demands', methods=['GET'])
def get_demands():
    demands = Demand.query.all()
    return jsonify([{
        'id': d.id,
        'customer_id': d.customer_id,
        'customer_name': d.customer.name if d.customer else None,
        'wedding_style': d.wedding_style,
        'color_theme': d.color_theme,
        'status': d.status
    } for d in demands])

@main.route('/api/demands', methods=['POST'])
def create_demand():
    data = request.json
    demand = Demand(
        customer_id=data.get('customer_id'),
        wedding_style=data.get('wedding_style'),
        color_theme=data.get('color_theme'),
        ceremony_location=data.get('ceremony_location'),
        reception_location=data.get('reception_location'),
        photography_style=data.get('photography_style'),
        music_preferences=data.get('music_preferences'),
        catering_requirements=data.get('catering_requirements'),
        special_requests=data.get('special_requests'),
        status=data.get('status', 'pending')
    )
    db.session.add(demand)
    db.session.commit()
    return jsonify({'message': 'Demand created successfully', 'id': demand.id}), 201

@main.route('/api/demands/<int:id>', methods=['GET'])
def get_demand(id):
    demand = Demand.query.get_or_404(id)
    return jsonify({
        'id': demand.id,
        'customer_id': demand.customer_id,
        'wedding_style': demand.wedding_style,
        'color_theme': demand.color_theme,
        'ceremony_location': demand.ceremony_location,
        'reception_location': demand.reception_location,
        'photography_style': demand.photography_style,
        'music_preferences': demand.music_preferences,
        'catering_requirements': demand.catering_requirements,
        'special_requests': demand.special_requests,
        'status': demand.status
    })

@main.route('/api/demands/<int:id>', methods=['PUT'])
def update_demand(id):
    demand = Demand.query.get_or_404(id)
    data = request.json
    
    demand.wedding_style = data.get('wedding_style', demand.wedding_style)
    demand.color_theme = data.get('color_theme', demand.color_theme)
    demand.ceremony_location = data.get('ceremony_location', demand.ceremony_location)
    demand.reception_location = data.get('reception_location', demand.reception_location)
    demand.photography_style = data.get('photography_style', demand.photography_style)
    demand.music_preferences = data.get('music_preferences', demand.music_preferences)
    demand.catering_requirements = data.get('catering_requirements', demand.catering_requirements)
    demand.special_requests = data.get('special_requests', demand.special_requests)
    demand.status = data.get('status', demand.status)
    
    db.session.commit()
    return jsonify({'message': 'Demand updated successfully'})

@main.route('/api/plans', methods=['GET'])
def get_plans():
    plans = Plan.query.all()
    return jsonify([{
        'id': p.id,
        'customer_id': p.customer_id,
        'customer_name': p.customer.name if p.customer else None,
        'plan_name': p.plan_name,
        'total_price': p.total_price,
        'final_price': p.final_price,
        'status': p.status
    } for p in plans])

@main.route('/api/plans', methods=['POST'])
def create_plan():
    data = request.json
    total_price = data.get('total_price', 0)
    discount = data.get('discount', 0)
    final_price = total_price - discount
    
    plan = Plan(
        customer_id=data.get('customer_id'),
        plan_name=data.get('plan_name'),
        description=data.get('description'),
        ceremony_details=data.get('ceremony_details'),
        reception_details=data.get('reception_details'),
        photography_details=data.get('photography_details'),
        music_details=data.get('music_details'),
        catering_details=data.get('catering_details'),
        decoration_details=data.get('decoration_details'),
        transportation_details=data.get('transportation_details'),
        other_services=data.get('other_services'),
        total_price=total_price,
        discount=discount,
        final_price=final_price,
        status=data.get('status', 'draft')
    )
    db.session.add(plan)
    db.session.commit()
    return jsonify({'message': 'Plan created successfully', 'id': plan.id}), 201

@main.route('/api/plans/<int:id>', methods=['GET'])
def get_plan(id):
    plan = Plan.query.get_or_404(id)
    return jsonify({
        'id': plan.id,
        'customer_id': plan.customer_id,
        'plan_name': plan.plan_name,
        'description': plan.description,
        'ceremony_details': plan.ceremony_details,
        'reception_details': plan.reception_details,
        'photography_details': plan.photography_details,
        'music_details': plan.music_details,
        'catering_details': plan.catering_details,
        'decoration_details': plan.decoration_details,
        'transportation_details': plan.transportation_details,
        'other_services': plan.other_services,
        'total_price': plan.total_price,
        'discount': plan.discount,
        'final_price': plan.final_price,
        'status': plan.status
    })

@main.route('/api/plans/<int:id>', methods=['PUT'])
def update_plan(id):
    plan = Plan.query.get_or_404(id)
    data = request.json
    
    plan.plan_name = data.get('plan_name', plan.plan_name)
    plan.description = data.get('description', plan.description)
    plan.ceremony_details = data.get('ceremony_details', plan.ceremony_details)
    plan.reception_details = data.get('reception_details', plan.reception_details)
    plan.photography_details = data.get('photography_details', plan.photography_details)
    plan.music_details = data.get('music_details', plan.music_details)
    plan.catering_details = data.get('catering_details', plan.catering_details)
    plan.decoration_details = data.get('decoration_details', plan.decoration_details)
    plan.transportation_details = data.get('transportation_details', plan.transportation_details)
    plan.other_services = data.get('other_services', plan.other_services)
    
    if data.get('total_price') is not None:
        plan.total_price = data.get('total_price')
    if data.get('discount') is not None:
        plan.discount = data.get('discount')
        plan.final_price = plan.total_price - plan.discount
    
    plan.status = data.get('status', plan.status)
    
    db.session.commit()
    return jsonify({'message': 'Plan updated successfully'})

@main.route('/api/contracts', methods=['GET'])
def get_contracts():
    contracts = Contract.query.all()
    return jsonify([{
        'id': c.id,
        'customer_id': c.customer_id,
        'customer_name': c.customer.name if c.customer else None,
        'contract_number': c.contract_number,
        'total_amount': c.total_amount,
        'status': c.status,
        'signing_date': c.signing_date.isoformat() if c.signing_date else None
    } for c in contracts])

@main.route('/api/contracts', methods=['POST'])
def create_contract():
    data = request.json
    contract = Contract(
        customer_id=data.get('customer_id'),
        plan_id=data.get('plan_id'),
        contract_number=data.get('contract_number'),
        signing_date=datetime.strptime(data.get('signing_date'), '%Y-%m-%d').date() if data.get('signing_date') else None,
        start_date=datetime.strptime(data.get('start_date'), '%Y-%m-%d').date() if data.get('start_date') else None,
        end_date=datetime.strptime(data.get('end_date'), '%Y-%m-%d').date() if data.get('end_date') else None,
        total_amount=data.get('total_amount'),
        deposit_amount=data.get('deposit_amount', 0),
        payment_terms=data.get('payment_terms'),
        terms_and_conditions=data.get('terms_and_conditions'),
        special_agreements=data.get('special_agreements'),
        status=data.get('status', 'draft')
    )
    db.session.add(contract)
    db.session.commit()
    return jsonify({'message': 'Contract created successfully', 'id': contract.id}), 201

@main.route('/api/contracts/<int:id>', methods=['GET'])
def get_contract(id):
    contract = Contract.query.get_or_404(id)
    return jsonify({
        'id': contract.id,
        'customer_id': contract.customer_id,
        'plan_id': contract.plan_id,
        'contract_number': contract.contract_number,
        'signing_date': contract.signing_date.isoformat() if contract.signing_date else None,
        'start_date': contract.start_date.isoformat() if contract.start_date else None,
        'end_date': contract.end_date.isoformat() if contract.end_date else None,
        'total_amount': contract.total_amount,
        'deposit_amount': contract.deposit_amount,
        'payment_terms': contract.payment_terms,
        'terms_and_conditions': contract.terms_and_conditions,
        'special_agreements': contract.special_agreements,
        'customer_signature': contract.customer_signature,
        'company_signature': contract.company_signature,
        'status': contract.status
    })

@main.route('/api/contracts/<int:id>', methods=['PUT'])
def update_contract(id):
    contract = Contract.query.get_or_404(id)
    data = request.json
    
    contract.plan_id = data.get('plan_id', contract.plan_id)
    contract.contract_number = data.get('contract_number', contract.contract_number)
    if data.get('signing_date'):
        contract.signing_date = datetime.strptime(data.get('signing_date'), '%Y-%m-%d').date()
    if data.get('start_date'):
        contract.start_date = datetime.strptime(data.get('start_date'), '%Y-%m-%d').date()
    if data.get('end_date'):
        contract.end_date = datetime.strptime(data.get('end_date'), '%Y-%m-%d').date()
    if data.get('total_amount') is not None:
        contract.total_amount = data.get('total_amount')
    if data.get('deposit_amount') is not None:
        contract.deposit_amount = data.get('deposit_amount')
    contract.payment_terms = data.get('payment_terms', contract.payment_terms)
    contract.terms_and_conditions = data.get('terms_and_conditions', contract.terms_and_conditions)
    contract.special_agreements = data.get('special_agreements', contract.special_agreements)
    if data.get('customer_signature') is not None:
        contract.customer_signature = data.get('customer_signature')
    if data.get('company_signature') is not None:
        contract.company_signature = data.get('company_signature')
    contract.status = data.get('status', contract.status)
    
    db.session.commit()
    return jsonify({'message': 'Contract updated successfully'})

@main.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    return jsonify([{
        'id': t.id,
        'customer_id': t.customer_id,
        'customer_name': t.customer.name if t.customer else None,
        'contract_id': t.contract_id,
        'milestone_id': t.milestone_id,
        'task_name': t.task_name,
        'description': t.description,
        'category': t.category,
        'assigned_to': t.assigned_to,
        'priority': t.priority,
        'start_date': t.start_date.isoformat() if t.start_date else None,
        'due_date': t.due_date.isoformat() if t.due_date else None,
        'completed_date': t.completed_date.isoformat() if t.completed_date else None,
        'status': t.status,
        'progress': t.progress,
        'estimated_cost': t.estimated_cost,
        'actual_cost': t.actual_cost,
        'dependencies': t.dependencies,
        'notes': t.notes
    } for t in tasks])

@main.route('/api/tasks/filter', methods=['GET'])
def filter_tasks():
    customer_id = request.args.get('customer_id')
    contract_id = request.args.get('contract_id')
    milestone_id = request.args.get('milestone_id')
    status = request.args.get('status')
    priority = request.args.get('priority')
    assigned_to = request.args.get('assigned_to')
    category = request.args.get('category')
    
    query = Task.query
    
    if customer_id:
        query = query.filter_by(customer_id=int(customer_id))
    if contract_id:
        query = query.filter_by(contract_id=int(contract_id))
    if milestone_id:
        query = query.filter_by(milestone_id=int(milestone_id))
    if status:
        query = query.filter_by(status=status)
    if priority:
        query = query.filter_by(priority=priority)
    if assigned_to:
        query = query.filter_by(assigned_to=assigned_to)
    if category:
        query = query.filter_by(category=category)
    
    tasks = query.all()
    return jsonify([{
        'id': t.id,
        'customer_id': t.customer_id,
        'customer_name': t.customer.name if t.customer else None,
        'task_name': t.task_name,
        'assigned_to': t.assigned_to,
        'priority': t.priority,
        'status': t.status,
        'progress': t.progress,
        'due_date': t.due_date.isoformat() if t.due_date else None,
        'category': t.category
    } for t in tasks])

@main.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.json
    task = Task(
        customer_id=data.get('customer_id'),
        contract_id=data.get('contract_id'),
        milestone_id=data.get('milestone_id'),
        task_name=data.get('task_name'),
        description=data.get('description'),
        category=data.get('category'),
        assigned_to=data.get('assigned_to'),
        priority=data.get('priority', 'medium'),
        start_date=datetime.strptime(data.get('start_date'), '%Y-%m-%d').date() if data.get('start_date') else None,
        due_date=datetime.strptime(data.get('due_date'), '%Y-%m-%d').date() if data.get('due_date') else None,
        status=data.get('status', 'pending'),
        progress=data.get('progress', 0),
        estimated_cost=data.get('estimated_cost', 0),
        actual_cost=data.get('actual_cost', 0),
        dependencies=data.get('dependencies'),
        notes=data.get('notes')
    )
    db.session.add(task)
    db.session.commit()
    return jsonify({'message': 'Task created successfully', 'id': task.id}), 201

@main.route('/api/tasks/<int:id>', methods=['GET'])
def get_task(id):
    task = Task.query.get_or_404(id)
    return jsonify({
        'id': task.id,
        'customer_id': task.customer_id,
        'contract_id': task.contract_id,
        'milestone_id': task.milestone_id,
        'task_name': task.task_name,
        'description': task.description,
        'category': task.category,
        'assigned_to': task.assigned_to,
        'priority': task.priority,
        'start_date': task.start_date.isoformat() if task.start_date else None,
        'due_date': task.due_date.isoformat() if task.due_date else None,
        'completed_date': task.completed_date.isoformat() if task.completed_date else None,
        'status': task.status,
        'progress': task.progress,
        'estimated_cost': task.estimated_cost,
        'actual_cost': task.actual_cost,
        'dependencies': task.dependencies,
        'notes': task.notes
    })

@main.route('/api/tasks/<int:id>', methods=['PUT'])
def update_task(id):
    task = Task.query.get_or_404(id)
    data = request.json
    
    task.task_name = data.get('task_name', task.task_name)
    task.description = data.get('description', task.description)
    task.category = data.get('category', task.category)
    task.assigned_to = data.get('assigned_to', task.assigned_to)
    task.priority = data.get('priority', task.priority)
    if data.get('milestone_id') is not None:
        task.milestone_id = data.get('milestone_id')
    if data.get('start_date'):
        task.start_date = datetime.strptime(data.get('start_date'), '%Y-%m-%d').date()
    if data.get('due_date'):
        task.due_date = datetime.strptime(data.get('due_date'), '%Y-%m-%d').date()
    if data.get('completed_date'):
        task.completed_date = datetime.strptime(data.get('completed_date'), '%Y-%m-%d').date()
    task.status = data.get('status', task.status)
    if data.get('progress') is not None:
        task.progress = data.get('progress')
    if data.get('estimated_cost') is not None:
        task.estimated_cost = data.get('estimated_cost')
    if data.get('actual_cost') is not None:
        task.actual_cost = data.get('actual_cost')
    task.dependencies = data.get('dependencies', task.dependencies)
    task.notes = data.get('notes', task.notes)
    
    db.session.commit()
    return jsonify({'message': 'Task updated successfully'})

@main.route('/api/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Task deleted successfully'})

@main.route('/api/progress', methods=['GET'])
def get_progress():
    progress_list = Progress.query.all()
    return jsonify([{
        'id': p.id,
        'task_id': p.task_id,
        'task_name': p.task.task_name if p.task else None,
        'update_date': p.update_date.isoformat(),
        'progress_percentage': p.progress_percentage,
        'status': p.status,
        'description': p.description,
        'work_done': p.work_done,
        'issues_encountered': p.issues_encountered,
        'solutions': p.solutions,
        'risks': p.risks,
        'mitigation_measures': p.mitigation_measures,
        'next_steps': p.next_steps,
        'resources_used': p.resources_used,
        'time_spent_hours': p.time_spent_hours,
        'cost_incurred': p.cost_incurred,
        'updated_by': p.updated_by,
        'verified_by': p.verified_by,
        'verification_date': p.verification_date.isoformat() if p.verification_date else None
    } for p in progress_list])

@main.route('/api/progress/task/<int:task_id>', methods=['GET'])
def get_progress_by_task(task_id):
    progress_list = Progress.query.filter_by(task_id=task_id).order_by(Progress.update_date.desc()).all()
    return jsonify([{
        'id': p.id,
        'task_id': p.task_id,
        'update_date': p.update_date.isoformat(),
        'progress_percentage': p.progress_percentage,
        'status': p.status,
        'description': p.description,
        'work_done': p.work_done,
        'issues_encountered': p.issues_encountered,
        'solutions': p.solutions,
        'risks': p.risks,
        'mitigation_measures': p.mitigation_measures,
        'next_steps': p.next_steps,
        'resources_used': p.resources_used,
        'time_spent_hours': p.time_spent_hours,
        'cost_incurred': p.cost_incurred,
        'updated_by': p.updated_by
    } for p in progress_list])

@main.route('/api/progress', methods=['POST'])
def create_progress():
    data = request.json
    progress = Progress(
        task_id=data.get('task_id'),
        progress_percentage=data.get('progress_percentage'),
        status=data.get('status'),
        description=data.get('description'),
        work_done=data.get('work_done'),
        issues_encountered=data.get('issues_encountered'),
        solutions=data.get('solutions'),
        risks=data.get('risks'),
        mitigation_measures=data.get('mitigation_measures'),
        next_steps=data.get('next_steps'),
        resources_used=data.get('resources_used'),
        time_spent_hours=data.get('time_spent_hours', 0),
        cost_incurred=data.get('cost_incurred', 0),
        updated_by=data.get('updated_by'),
        verified_by=data.get('verified_by'),
        verification_date=datetime.strptime(data.get('verification_date'), '%Y-%m-%d').date() if data.get('verification_date') else None
    )
    db.session.add(progress)
    
    task = Task.query.get(data.get('task_id'))
    if task:
        task.progress = data.get('progress_percentage', task.progress)
        if data.get('status'):
            task.status = data.get('status')
        if data.get('cost_incurred'):
            task.actual_cost = task.actual_cost + data.get('cost_incurred')
    
    db.session.commit()
    return jsonify({'message': 'Progress created successfully', 'id': progress.id}), 201

@main.route('/api/progress/<int:id>', methods=['GET'])
def get_progress_detail(id):
    progress = Progress.query.get_or_404(id)
    return jsonify({
        'id': progress.id,
        'task_id': progress.task_id,
        'update_date': progress.update_date.isoformat(),
        'progress_percentage': progress.progress_percentage,
        'status': progress.status,
        'description': progress.description,
        'work_done': progress.work_done,
        'issues_encountered': progress.issues_encountered,
        'solutions': progress.solutions,
        'risks': progress.risks,
        'mitigation_measures': progress.mitigation_measures,
        'next_steps': progress.next_steps,
        'resources_used': progress.resources_used,
        'time_spent_hours': progress.time_spent_hours,
        'cost_incurred': progress.cost_incurred,
        'updated_by': progress.updated_by,
        'verified_by': progress.verified_by,
        'verification_date': progress.verification_date.isoformat() if progress.verification_date else None
    })

@main.route('/api/milestones', methods=['GET'])
def get_milestones():
    milestones = Milestone.query.all()
    return jsonify([{
        'id': m.id,
        'customer_id': m.customer_id,
        'customer_name': m.customer.name if m.customer else None,
        'contract_id': m.contract_id,
        'milestone_name': m.milestone_name,
        'description': m.description,
        'stage': m.stage,
        'milestone_date': m.milestone_date.isoformat() if m.milestone_date else None,
        'target_date': m.target_date.isoformat() if m.target_date else None,
        'completed_date': m.completed_date.isoformat() if m.completed_date else None,
        'status': m.status,
        'importance': m.importance,
        'is_reminder_enabled': m.is_reminder_enabled,
        'reminder_days_before': m.reminder_days_before,
        'notes': m.notes
    } for m in milestones])

@main.route('/api/milestones/customer/<int:customer_id>', methods=['GET'])
def get_milestones_by_customer(customer_id):
    milestones = Milestone.query.filter_by(customer_id=customer_id).order_by(Milestone.target_date).all()
    return jsonify([{
        'id': m.id,
        'milestone_name': m.milestone_name,
        'description': m.description,
        'stage': m.stage,
        'milestone_date': m.milestone_date.isoformat() if m.milestone_date else None,
        'target_date': m.target_date.isoformat() if m.target_date else None,
        'completed_date': m.completed_date.isoformat() if m.completed_date else None,
        'status': m.status,
        'importance': m.importance
    } for m in milestones])

@main.route('/api/milestones', methods=['POST'])
def create_milestone():
    data = request.json
    milestone = Milestone(
        customer_id=data.get('customer_id'),
        contract_id=data.get('contract_id'),
        milestone_name=data.get('milestone_name'),
        description=data.get('description'),
        stage=data.get('stage'),
        milestone_date=datetime.strptime(data.get('milestone_date'), '%Y-%m-%d').date() if data.get('milestone_date') else None,
        target_date=datetime.strptime(data.get('target_date'), '%Y-%m-%d').date() if data.get('target_date') else None,
        status=data.get('status', 'pending'),
        importance=data.get('importance', 'medium'),
        is_reminder_enabled=data.get('is_reminder_enabled', True),
        reminder_days_before=data.get('reminder_days_before', 3),
        notes=data.get('notes')
    )
    db.session.add(milestone)
    db.session.commit()
    return jsonify({'message': 'Milestone created successfully', 'id': milestone.id}), 201

@main.route('/api/milestones/<int:id>', methods=['GET'])
def get_milestone(id):
    milestone = Milestone.query.get_or_404(id)
    return jsonify({
        'id': milestone.id,
        'customer_id': milestone.customer_id,
        'contract_id': milestone.contract_id,
        'milestone_name': milestone.milestone_name,
        'description': milestone.description,
        'stage': milestone.stage,
        'milestone_date': milestone.milestone_date.isoformat() if milestone.milestone_date else None,
        'target_date': milestone.target_date.isoformat() if milestone.target_date else None,
        'completed_date': milestone.completed_date.isoformat() if milestone.completed_date else None,
        'status': milestone.status,
        'importance': milestone.importance,
        'is_reminder_enabled': milestone.is_reminder_enabled,
        'reminder_days_before': milestone.reminder_days_before,
        'notes': milestone.notes
    })

@main.route('/api/milestones/<int:id>', methods=['PUT'])
def update_milestone(id):
    milestone = Milestone.query.get_or_404(id)
    data = request.json
    
    milestone.milestone_name = data.get('milestone_name', milestone.milestone_name)
    milestone.description = data.get('description', milestone.description)
    milestone.stage = data.get('stage', milestone.stage)
    if data.get('milestone_date'):
        milestone.milestone_date = datetime.strptime(data.get('milestone_date'), '%Y-%m-%d').date()
    if data.get('target_date'):
        milestone.target_date = datetime.strptime(data.get('target_date'), '%Y-%m-%d').date()
    if data.get('completed_date'):
        milestone.completed_date = datetime.strptime(data.get('completed_date'), '%Y-%m-%d').date()
    milestone.status = data.get('status', milestone.status)
    milestone.importance = data.get('importance', milestone.importance)
    if data.get('is_reminder_enabled') is not None:
        milestone.is_reminder_enabled = data.get('is_reminder_enabled')
    if data.get('reminder_days_before') is not None:
        milestone.reminder_days_before = data.get('reminder_days_before')
    milestone.notes = data.get('notes', milestone.notes)
    
    db.session.commit()
    return jsonify({'message': 'Milestone updated successfully'})

@main.route('/api/milestones/<int:id>', methods=['DELETE'])
def delete_milestone(id):
    milestone = Milestone.query.get_or_404(id)
    db.session.delete(milestone)
    db.session.commit()
    return jsonify({'message': 'Milestone deleted successfully'})

@main.route('/api/communications', methods=['GET'])
def get_communications():
    communications = Communication.query.all()
    return jsonify([{
        'id': c.id,
        'customer_id': c.customer_id,
        'customer_name': c.customer.name if c.customer else None,
        'task_id': c.task_id,
        'contract_id': c.contract_id,
        'communication_type': c.communication_type,
        'subject': c.subject,
        'content': c.content,
        'sender': c.sender,
        'receiver': c.receiver,
        'communication_date': c.communication_date.isoformat(),
        'is_important': c.is_important,
        'attachments': c.attachments,
        'related_changes': c.related_changes,
        'next_follow_up': c.next_follow_up.isoformat() if c.next_follow_up else None,
        'notes': c.notes
    } for c in communications])

@main.route('/api/communications/customer/<int:customer_id>', methods=['GET'])
def get_communications_by_customer(customer_id):
    communications = Communication.query.filter_by(customer_id=customer_id).order_by(Communication.communication_date.desc()).all()
    return jsonify([{
        'id': c.id,
        'communication_type': c.communication_type,
        'subject': c.subject,
        'content': c.content,
        'sender': c.sender,
        'receiver': c.receiver,
        'communication_date': c.communication_date.isoformat(),
        'is_important': c.is_important
    } for c in communications])

@main.route('/api/communications/task/<int:task_id>', methods=['GET'])
def get_communications_by_task(task_id):
    communications = Communication.query.filter_by(task_id=task_id).order_by(Communication.communication_date.desc()).all()
    return jsonify([{
        'id': c.id,
        'communication_type': c.communication_type,
        'subject': c.subject,
        'content': c.content,
        'sender': c.sender,
        'receiver': c.receiver,
        'communication_date': c.communication_date.isoformat(),
        'is_important': c.is_important
    } for c in communications])

@main.route('/api/communications', methods=['POST'])
def create_communication():
    data = request.json
    communication = Communication(
        customer_id=data.get('customer_id'),
        task_id=data.get('task_id'),
        contract_id=data.get('contract_id'),
        communication_type=data.get('communication_type'),
        subject=data.get('subject'),
        content=data.get('content'),
        sender=data.get('sender'),
        receiver=data.get('receiver'),
        communication_date=datetime.strptime(data.get('communication_date'), '%Y-%m-%dT%H:%M:%S') if data.get('communication_date') else datetime.utcnow(),
        is_important=data.get('is_important', False),
        attachments=data.get('attachments'),
        related_changes=data.get('related_changes'),
        next_follow_up=datetime.strptime(data.get('next_follow_up'), '%Y-%m-%dT%H:%M:%S') if data.get('next_follow_up') else None,
        notes=data.get('notes')
    )
    db.session.add(communication)
    db.session.commit()
    return jsonify({'message': 'Communication created successfully', 'id': communication.id}), 201

@main.route('/api/communications/<int:id>', methods=['GET'])
def get_communication(id):
    communication = Communication.query.get_or_404(id)
    return jsonify({
        'id': communication.id,
        'customer_id': communication.customer_id,
        'task_id': communication.task_id,
        'contract_id': communication.contract_id,
        'communication_type': communication.communication_type,
        'subject': communication.subject,
        'content': communication.content,
        'sender': communication.sender,
        'receiver': communication.receiver,
        'communication_date': communication.communication_date.isoformat(),
        'is_important': communication.is_important,
        'attachments': communication.attachments,
        'related_changes': communication.related_changes,
        'next_follow_up': communication.next_follow_up.isoformat() if communication.next_follow_up else None,
        'notes': communication.notes
    })

@main.route('/api/progress/stats', methods=['GET'])
def get_progress_stats():
    from sqlalchemy import func
    
    total_tasks = Task.query.count()
    completed_tasks = Task.query.filter_by(status='completed').count()
    in_progress_tasks = Task.query.filter_by(status='in_progress').count()
    pending_tasks = Task.query.filter_by(status='pending').count()
    
    avg_progress = db.session.query(func.avg(Task.progress)).scalar() or 0
    
    today = datetime.utcnow().date()
    overdue_tasks = Task.query.filter(Task.due_date < today, Task.status != 'completed').count()
    
    upcoming_milestones = Milestone.query.filter(
        Milestone.target_date >= today,
        Milestone.target_date <= today + timedelta(days=7),
        Milestone.status != 'completed'
    ).count()
    
    return jsonify({
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'in_progress_tasks': in_progress_tasks,
        'pending_tasks': pending_tasks,
        'avg_progress': round(avg_progress, 2),
        'overdue_tasks': overdue_tasks,
        'upcoming_milestones': upcoming_milestones
    })

@main.route('/api/progress/risks', methods=['GET'])
def get_risk_summary():
    high_risk_tasks = Task.query.filter(
        Task.status == 'in_progress',
        Task.progress < 50
    ).all()
    
    risks = []
    for task in high_risk_tasks:
        latest_progress = Progress.query.filter_by(task_id=task.id).order_by(Progress.update_date.desc()).first()
        risks.append({
            'task_id': task.id,
            'task_name': task.task_name,
            'customer_name': task.customer.name if task.customer else None,
            'progress': task.progress,
            'status': task.status,
            'due_date': task.due_date.isoformat() if task.due_date else None,
            'priority': task.priority,
            'latest_issue': latest_progress.issues_encountered if latest_progress else None
        })
    
    return jsonify(risks)

@main.route('/api/progress/gantt', methods=['GET'])
def get_gantt_data():
    customer_id = request.args.get('customer_id')
    
    query = Task.query
    if customer_id:
        query = query.filter_by(customer_id=int(customer_id))
    
    tasks = query.all()
    
    gantt_data = []
    for task in tasks:
        gantt_data.append({
            'id': task.id,
            'name': task.task_name,
            'start': task.start_date.isoformat() if task.start_date else None,
            'end': task.due_date.isoformat() if task.due_date else None,
            'progress': task.progress,
            'status': task.status,
            'priority': task.priority,
            'assigned_to': task.assigned_to,
            'category': task.category,
            'milestone_id': task.milestone_id
        })
    
    return jsonify(gantt_data)

@main.route('/api/payments', methods=['GET'])
def get_payments():
    payments = Payment.query.all()
    return jsonify([{
        'id': p.id,
        'customer_id': p.customer_id,
        'customer_name': p.customer.name if p.customer else None,
        'payment_number': p.payment_number,
        'payment_type': p.payment_type,
        'amount': p.amount,
        'status': p.status,
        'payment_date': p.payment_date.isoformat() if p.payment_date else None
    } for p in payments])

@main.route('/api/payments', methods=['POST'])
def create_payment():
    data = request.json
    payment = Payment(
        customer_id=data.get('customer_id'),
        contract_id=data.get('contract_id'),
        payment_number=data.get('payment_number'),
        payment_type=data.get('payment_type'),
        payment_date=datetime.strptime(data.get('payment_date'), '%Y-%m-%d').date() if data.get('payment_date') else None,
        amount=data.get('amount'),
        payment_method=data.get('payment_method'),
        reference_number=data.get('reference_number'),
        description=data.get('description'),
        status=data.get('status', 'pending'),
        notes=data.get('notes')
    )
    db.session.add(payment)
    db.session.commit()
    return jsonify({'message': 'Payment created successfully', 'id': payment.id}), 201

@main.route('/api/payments/<int:id>', methods=['GET'])
def get_payment(id):
    payment = Payment.query.get_or_404(id)
    return jsonify({
        'id': payment.id,
        'customer_id': payment.customer_id,
        'contract_id': payment.contract_id,
        'payment_number': payment.payment_number,
        'payment_type': payment.payment_type,
        'payment_date': payment.payment_date.isoformat() if payment.payment_date else None,
        'amount': payment.amount,
        'payment_method': payment.payment_method,
        'reference_number': payment.reference_number,
        'description': payment.description,
        'status': payment.status,
        'notes': payment.notes
    })

@main.route('/api/payments/<int:id>', methods=['PUT'])
def update_payment(id):
    payment = Payment.query.get_or_404(id)
    data = request.json
    
    payment.payment_type = data.get('payment_type', payment.payment_type)
    if data.get('payment_date'):
        payment.payment_date = datetime.strptime(data.get('payment_date'), '%Y-%m-%d').date()
    if data.get('amount') is not None:
        payment.amount = data.get('amount')
    payment.payment_method = data.get('payment_method', payment.payment_method)
    payment.reference_number = data.get('reference_number', payment.reference_number)
    payment.description = data.get('description', payment.description)
    payment.status = data.get('status', payment.status)
    payment.notes = data.get('notes', payment.notes)
    
    db.session.commit()
    return jsonify({'message': 'Payment updated successfully'})
