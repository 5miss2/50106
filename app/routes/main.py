from datetime import datetime
from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from app import db
from app.models import Customer, Demand, Plan, Contract, Task, Progress, Payment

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
        'task_name': t.task_name,
        'assigned_to': t.assigned_to,
        'priority': t.priority,
        'status': t.status,
        'progress': t.progress,
        'due_date': t.due_date.isoformat() if t.due_date else None
    } for t in tasks])

@main.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.json
    task = Task(
        customer_id=data.get('customer_id'),
        contract_id=data.get('contract_id'),
        task_name=data.get('task_name'),
        description=data.get('description'),
        assigned_to=data.get('assigned_to'),
        priority=data.get('priority', 'medium'),
        start_date=datetime.strptime(data.get('start_date'), '%Y-%m-%d').date() if data.get('start_date') else None,
        due_date=datetime.strptime(data.get('due_date'), '%Y-%m-%d').date() if data.get('due_date') else None,
        status=data.get('status', 'pending'),
        progress=data.get('progress', 0),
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
        'task_name': task.task_name,
        'description': task.description,
        'assigned_to': task.assigned_to,
        'priority': task.priority,
        'start_date': task.start_date.isoformat() if task.start_date else None,
        'due_date': task.due_date.isoformat() if task.due_date else None,
        'completed_date': task.completed_date.isoformat() if task.completed_date else None,
        'status': task.status,
        'progress': task.progress,
        'notes': task.notes
    })

@main.route('/api/tasks/<int:id>', methods=['PUT'])
def update_task(id):
    task = Task.query.get_or_404(id)
    data = request.json
    
    task.task_name = data.get('task_name', task.task_name)
    task.description = data.get('description', task.description)
    task.assigned_to = data.get('assigned_to', task.assigned_to)
    task.priority = data.get('priority', task.priority)
    if data.get('start_date'):
        task.start_date = datetime.strptime(data.get('start_date'), '%Y-%m-%d').date()
    if data.get('due_date'):
        task.due_date = datetime.strptime(data.get('due_date'), '%Y-%m-%d').date()
    if data.get('completed_date'):
        task.completed_date = datetime.strptime(data.get('completed_date'), '%Y-%m-%d').date()
    task.status = data.get('status', task.status)
    if data.get('progress') is not None:
        task.progress = data.get('progress')
    task.notes = data.get('notes', task.notes)
    
    db.session.commit()
    return jsonify({'message': 'Task updated successfully'})

@main.route('/api/progress', methods=['GET'])
def get_progress():
    progress_list = Progress.query.all()
    return jsonify([{
        'id': p.id,
        'task_id': p.task_id,
        'task_name': p.task.task_name if p.task else None,
        'update_date': p.update_date.isoformat(),
        'progress_percentage': p.progress_percentage,
        'status': p.status
    } for p in progress_list])

@main.route('/api/progress', methods=['POST'])
def create_progress():
    data = request.json
    progress = Progress(
        task_id=data.get('task_id'),
        progress_percentage=data.get('progress_percentage'),
        status=data.get('status'),
        description=data.get('description'),
        issues_encountered=data.get('issues_encountered'),
        solutions=data.get('solutions'),
        next_steps=data.get('next_steps'),
        updated_by=data.get('updated_by')
    )
    db.session.add(progress)
    
    task = Task.query.get(data.get('task_id'))
    if task:
        task.progress = data.get('progress_percentage', task.progress)
        if data.get('status'):
            task.status = data.get('status')
    
    db.session.commit()
    return jsonify({'message': 'Progress created successfully', 'id': progress.id}), 201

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
