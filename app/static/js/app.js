document.addEventListener('DOMContentLoaded', function() {
    initializeNavigation();
    initializeModals();
    loadDashboardData();
    loadAllData();
});

function initializeNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            navLinks.forEach(l => l.classList.remove('active'));
            this.classList.add('active');
            
            const sections = document.querySelectorAll('.section');
            sections.forEach(s => s.classList.remove('active'));
            
            const sectionId = this.getAttribute('data-section');
            document.getElementById(sectionId).classList.add('active');
            
            loadSectionData(sectionId);
        });
    });
}

function loadSectionData(sectionId) {
    switch(sectionId) {
        case 'dashboard':
            loadDashboardData();
            break;
        case 'customers':
            loadCustomers();
            break;
        case 'demands':
            loadDemands();
            loadCustomersForSelect('demand-customer');
            break;
        case 'plans':
            loadPlans();
            loadCustomersForSelect('plan-customer');
            break;
        case 'contracts':
            loadContracts();
            loadCustomersForSelect('contract-customer');
            loadPlansForSelect('contract-plan');
            break;
        case 'milestones':
            loadMilestones();
            loadCustomersForSelect('milestone-customer');
            loadContractsForSelect('milestone-contract');
            loadCustomersForSelect('milestone-customer-filter');
            break;
        case 'tasks':
            loadTasks();
            loadCustomersForSelect('task-customer');
            loadContractsForSelect('task-contract');
            loadMilestonesForSelect('task-milestone');
            loadCustomersForSelect('task-customer-filter');
            break;
        case 'progress':
            loadProgress();
            loadTasksForSelect('progress-task');
            loadTasksForSelect('progress-task-filter');
            loadTasksForSelect('task-detail-select');
            loadGanttChart();
            break;
        case 'communications':
            loadCommunications();
            loadCustomersForSelect('communication-customer');
            loadTasksForSelect('communication-task');
            loadContractsForSelect('communication-contract');
            loadCustomersForSelect('comm-customer-filter');
            break;
        case 'payments':
            loadPayments();
            loadCustomersForSelect('payment-customer');
            loadContractsForSelect('payment-contract');
            break;
    }
}

function loadAllData() {
    loadCustomers();
    loadDemands();
    loadPlans();
    loadContracts();
    loadMilestones();
    loadTasks();
    loadProgress();
    loadCommunications();
    loadPayments();
}

async function fetchData(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    if (data && (method === 'POST' || method === 'PUT')) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(url, options);
        if (response.ok) {
            return await response.json();
        } else {
            console.error('API error:', response.statusText);
            return null;
        }
    } catch (error) {
        console.error('Fetch error:', error);
        return null;
    }
}

async function loadDashboardData() {
    const customers = await fetchData('/api/customers');
    const tasks = await fetchData('/api/tasks');
    const contracts = await fetchData('/api/contracts');
    const payments = await fetchData('/api/payments');
    const progressStats = await fetchData('/api/progress/stats');
    const riskAlerts = await fetchData('/api/progress/risks');
    
    document.getElementById('customer-count').textContent = customers ? customers.length : 0;
    
    const activeTasks = tasks ? tasks.filter(t => t.status === 'in_progress').length : 0;
    document.getElementById('task-count').textContent = activeTasks;
    
    const signedContracts = contracts ? contracts.filter(c => c.status === 'signed' || c.status === 'active').length : 0;
    document.getElementById('contract-count').textContent = signedContracts;
    
    const totalRevenue = payments ? payments
        .filter(p => p.status === 'paid')
        .reduce((sum, p) => sum + p.amount, 0) : 0;
    document.getElementById('revenue-count').textContent = '¥' + totalRevenue.toFixed(2);
    
    if (progressStats) {
        document.getElementById('total-tasks').textContent = progressStats.total_tasks;
        document.getElementById('completed-tasks').textContent = progressStats.completed_tasks;
        document.getElementById('in-progress-tasks').textContent = progressStats.in_progress_tasks;
        document.getElementById('pending-tasks').textContent = progressStats.pending_tasks;
        document.getElementById('avg-progress').textContent = progressStats.avg_progress + '%';
        document.getElementById('overdue-tasks').textContent = progressStats.overdue_tasks;
    }
    
    renderRiskAlerts(riskAlerts);
}

function renderRiskAlerts(risks) {
    const container = document.getElementById('risk-alerts-content');
    if (!risks || risks.length === 0) {
        container.innerHTML = '<p class="no-risks">暂无风险预警</p>';
        return;
    }
    
    container.innerHTML = risks.map(risk => `
        <div class="risk-alert-item">
            <div class="risk-header">
                <span class="risk-task-name">${risk.task_name}</span>
                <span class="risk-customer">${risk.customer_name || '-'}</span>
            </div>
            <div class="risk-details">
                <span class="progress-low">进度: ${risk.progress}%</span>
                <span class="status-badge status-${risk.status}">${getTaskStatusText(risk.status)}</span>
                <span class="priority-${risk.priority}">优先级: ${getPriorityText(risk.priority)}</span>
            </div>
            ${risk.latest_issue ? `<div class="risk-issue">问题: ${risk.latest_issue}</div>` : ''}
        </div>
    `).join('');
}

async function loadMilestones() {
    const milestones = await fetchData('/api/milestones');
    const timeline = document.getElementById('milestone-timeline');
    const tbody = document.querySelector('#milestones-table tbody');
    
    if (!milestones || milestones.length === 0) {
        timeline.innerHTML = '<p class="empty-state">暂无里程碑数据</p>';
        tbody.innerHTML = '<tr><td colspan="8" class="empty-state"><p>暂无里程碑数据</p><button class="btn btn-primary" onclick="openMilestoneModal()">创建第一个里程碑</button></td></tr>';
        return;
    }
    
    renderMilestoneTimeline(milestones);
    renderMilestoneTable(milestones, tbody);
}

function renderMilestoneTimeline(milestones) {
    const timeline = document.getElementById('milestone-timeline');
    
    const sortedMilestones = [...milestones].sort((a, b) => {
        const dateA = a.target_date ? new Date(a.target_date) : new Date();
        const dateB = b.target_date ? new Date(b.target_date) : new Date();
        return dateA - dateB;
    });
    
    timeline.innerHTML = sortedMilestones.map(milestone => `
        <div class="timeline-item stage-${milestone.stage || 'default'} status-${milestone.status}">
            <div class="timeline-marker"></div>
            <div class="timeline-content">
                <div class="timeline-header">
                    <h4 class="milestone-name">${milestone.milestone_name}</h4>
                    <span class="importance-badge importance-${milestone.importance}">${getMilestoneImportanceText(milestone.importance)}</span>
                </div>
                <div class="timeline-meta">
                    <span class="stage-badge">${getMilestoneStageText(milestone.stage)}</span>
                    <span class="milestone-date">${milestone.target_date || '未设置日期'}</span>
                    <span class="status-badge status-${milestone.status}">${getTaskStatusText(milestone.status)}</span>
                </div>
                ${milestone.description ? `<p class="milestone-desc">${milestone.description}</p>` : ''}
                <div class="timeline-actions">
                    <button class="btn btn-secondary" onclick="editMilestone(${milestone.id})">编辑</button>
                    <button class="btn btn-danger" onclick="deleteMilestone(${milestone.id})">删除</button>
                </div>
            </div>
        </div>
    `).join('');
}

function renderMilestoneTable(milestones, tbody) {
    tbody.innerHTML = milestones.map(milestone => `
        <tr>
            <td>${milestone.id}</td>
            <td>${milestone.milestone_name}</td>
            <td>${milestone.customer_name || '-'}</td>
            <td><span class="stage-badge">${getMilestoneStageText(milestone.stage)}</span></td>
            <td>${milestone.target_date || '-'}</td>
            <td><span class="importance-badge importance-${milestone.importance}">${getMilestoneImportanceText(milestone.importance)}</span></td>
            <td><span class="status-badge status-${milestone.status}">${getTaskStatusText(milestone.status)}</span></td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="editMilestone(${milestone.id})">编辑</button>
                    <button class="btn btn-danger" onclick="deleteMilestone(${milestone.id})">删除</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function filterMilestones() {
    const customerId = document.getElementById('milestone-customer-filter').value;
    let milestones = await fetchData('/api/milestones');
    
    if (customerId) {
        milestones = milestones.filter(m => m.customer_id === parseInt(customerId));
    }
    
    const timeline = document.getElementById('milestone-timeline');
    const tbody = document.querySelector('#milestones-table tbody');
    
    if (!milestones || milestones.length === 0) {
        timeline.innerHTML = '<p class="empty-state">暂无里程碑数据</p>';
        tbody.innerHTML = '<tr><td colspan="8" class="empty-state"><p>暂无里程碑数据</p></td></tr>';
        return;
    }
    
    renderMilestoneTimeline(milestones);
    renderMilestoneTable(milestones, tbody);
}

async function editMilestone(id) {
    const milestone = await fetchData(`/api/milestones/${id}`);
    if (!milestone) return;
    
    document.getElementById('milestone-modal-title').textContent = '编辑里程碑';
    document.getElementById('milestone-id').value = milestone.id;
    document.getElementById('milestone-customer').value = milestone.customer_id || '';
    document.getElementById('milestone-contract').value = milestone.contract_id || '';
    document.getElementById('milestone-name').value = milestone.milestone_name || '';
    document.getElementById('milestone-description').value = milestone.description || '';
    document.getElementById('milestone-stage').value = milestone.stage || '';
    document.getElementById('milestone-importance').value = milestone.importance || 'medium';
    document.getElementById('milestone-target-date').value = milestone.target_date || '';
    document.getElementById('milestone-date').value = milestone.milestone_date || '';
    document.getElementById('milestone-reminder').value = milestone.is_reminder_enabled ? 'true' : 'false';
    document.getElementById('milestone-reminder-days').value = milestone.reminder_days_before || 3;
    document.getElementById('milestone-status').value = milestone.status || 'pending';
    document.getElementById('milestone-notes').value = milestone.notes || '';
    
    openModal('milestone-modal');
}

async function deleteMilestone(id) {
    if (!confirm('确定要删除此里程碑吗？')) return;
    
    const result = await fetchData(`/api/milestones/${id}`, 'DELETE');
    if (result) {
        alert('里程碑删除成功！');
        loadMilestones();
    }
}

async function loadCommunications() {
    const communications = await fetchData('/api/communications');
    const tbody = document.querySelector('#communications-table tbody');
    
    if (!communications || communications.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="empty-state"><p>暂无通信记录</p><button class="btn btn-primary" onclick="openCommunicationModal()">添加第一条通信记录</button></td></tr>';
        return;
    }
    
    tbody.innerHTML = communications.map(comm => `
        <tr>
            <td>${comm.id}</td>
            <td>${comm.customer_name || '-'}</td>
            <td><span class="comm-type-badge comm-${comm.communication_type}">${getCommunicationTypeText(comm.communication_type)}</span></td>
            <td>${comm.subject || '-'}</td>
            <td>${comm.sender || '-'}</td>
            <td>${comm.receiver || '-'}</td>
            <td>${comm.communication_date ? new Date(comm.communication_date).toLocaleString() : '-'}</td>
            <td>${comm.is_important ? '<span class="important-mark">★</span>' : ''}</td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="viewCommunication(${comm.id})">查看</button>
                    <button class="btn btn-danger" onclick="deleteCommunication(${comm.id})">删除</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function filterCommunications() {
    const customerId = document.getElementById('comm-customer-filter').value;
    const commType = document.getElementById('comm-type-filter').value;
    let communications = await fetchData('/api/communications');
    
    if (customerId) {
        communications = communications.filter(c => c.customer_id === parseInt(customerId));
    }
    if (commType) {
        communications = communications.filter(c => c.communication_type === commType);
    }
    
    const tbody = document.querySelector('#communications-table tbody');
    
    if (!communications || communications.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="empty-state"><p>暂无通信记录</p></td></tr>';
        return;
    }
    
    tbody.innerHTML = communications.map(comm => `
        <tr>
            <td>${comm.id}</td>
            <td>${comm.customer_name || '-'}</td>
            <td><span class="comm-type-badge comm-${comm.communication_type}">${getCommunicationTypeText(comm.communication_type)}</span></td>
            <td>${comm.subject || '-'}</td>
            <td>${comm.sender || '-'}</td>
            <td>${comm.receiver || '-'}</td>
            <td>${comm.communication_date ? new Date(comm.communication_date).toLocaleString() : '-'}</td>
            <td>${comm.is_important ? '<span class="important-mark">★</span>' : ''}</td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="viewCommunication(${comm.id})">查看</button>
                    <button class="btn btn-danger" onclick="deleteCommunication(${comm.id})">删除</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function viewCommunication(id) {
    const comm = await fetchData(`/api/communications/${id}`);
    if (!comm) return;
    
    document.getElementById('communication-modal-title').textContent = '查看/编辑通信记录';
    document.getElementById('communication-id').value = comm.id;
    document.getElementById('communication-customer').value = comm.customer_id || '';
    document.getElementById('communication-task').value = comm.task_id || '';
    document.getElementById('communication-contract').value = comm.contract_id || '';
    document.getElementById('communication-type').value = comm.communication_type || 'phone';
    document.getElementById('communication-subject').value = comm.subject || '';
    document.getElementById('communication-content').value = comm.content || '';
    document.getElementById('communication-sender').value = comm.sender || '';
    document.getElementById('communication-receiver').value = comm.receiver || '';
    document.getElementById('communication-date').value = comm.communication_date ? comm.communication_date.slice(0, 16) : '';
    document.getElementById('communication-important').value = comm.is_important ? 'true' : 'false';
    document.getElementById('communication-attachments').value = comm.attachments || '';
    document.getElementById('communication-changes').value = comm.related_changes || '';
    document.getElementById('communication-follow-up').value = comm.next_follow_up ? comm.next_follow_up.slice(0, 16) : '';
    document.getElementById('communication-notes').value = comm.notes || '';
    
    openModal('communication-modal');
}

async function deleteCommunication(id) {
    if (!confirm('确定要删除此通信记录吗？')) return;
    
    const result = await fetchData(`/api/communications/${id}`, 'DELETE');
    if (result) {
        alert('通信记录删除成功！');
        loadCommunications();
    }
}

async function loadMilestonesForSelect(selectId) {
    const milestones = await fetchData('/api/milestones');
    const select = document.getElementById(selectId);
    if (!select) return;
    
    if (!milestones || milestones.length === 0) {
        select.innerHTML = '<option value="">请选择里程碑</option>';
        return;
    }
    
    const currentValue = select.value;
    select.innerHTML = '<option value="">请选择里程碑</option>' + 
        milestones.map(m => `<option value="${m.id}">${m.milestone_name} (${m.target_date || '无日期'})</option>`).join('');
    select.value = currentValue;
}

async function filterTasks() {
    const customerId = document.getElementById('task-customer-filter').value;
    const status = document.getElementById('task-status-filter').value;
    const priority = document.getElementById('task-priority-filter').value;
    
    let url = '/api/tasks/filter?';
    if (customerId) url += `customer_id=${customerId}&`;
    if (status) url += `status=${status}&`;
    if (priority) url += `priority=${priority}&`;
    
    const tasks = await fetchData(url);
    const tbody = document.querySelector('#tasks-table tbody');
    
    if (!tasks || tasks.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="empty-state"><p>暂无任务数据</p></td></tr>';
        return;
    }
    
    renderTaskTable(tasks, tbody);
}

function renderTaskTable(tasks, tbody) {
    tbody.innerHTML = tasks.map(task => `
        <tr>
            <td>${task.id}</td>
            <td>${task.task_name}</td>
            <td>${task.customer_name || '-'}</td>
            <td>${task.assigned_to || '-'}</td>
            <td><span class="priority-${task.priority}">${getPriorityText(task.priority)}</span></td>
            <td>${task.due_date || '-'}</td>
            <td>
                <div class="progress-bar">
                    <div class="progress-bar-fill" style="width: ${task.progress}%"></div>
                </div>
                <small>${task.progress}%</small>
            </td>
            <td><span class="status-badge status-${task.status}">${getTaskStatusText(task.status)}</span></td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="editTask(${task.id})">编辑</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function filterProgressByTask() {
    const taskId = document.getElementById('progress-task-filter').value;
    let progressList;
    
    if (taskId) {
        progressList = await fetchData(`/api/progress/task/${taskId}`);
    } else {
        progressList = await fetchData('/api/progress');
    }
    
    const tbody = document.querySelector('#progress-table tbody');
    
    if (!progressList || progressList.length === 0) {
        tbody.innerHTML = '<tr><td colspan="10" class="empty-state"><p>暂无进度更新数据</p></td></tr>';
        return;
    }
    
    renderProgressTable(progressList, tbody);
}

function renderProgressTable(progressList, tbody) {
    tbody.innerHTML = progressList.map(progress => `
        <tr>
            <td>${progress.id}</td>
            <td>${progress.task_name || '-'}</td>
            <td>${progress.update_date ? new Date(progress.update_date).toLocaleDateString() : '-'}</td>
            <td>${progress.progress_percentage}%</td>
            <td><span class="status-badge status-${progress.status}">${getTaskStatusText(progress.status)}</span></td>
            <td>${progress.work_done || '-'}</td>
            <td>${progress.issues_encountered || '-'}</td>
            <td>${progress.solutions || '-'}</td>
            <td>${progress.updated_by || '-'}</td>
            <td>
                <div class="action-buttons">
                </div>
            </td>
        </tr>
    `).join('');
}

async function loadGanttChart() {
    const ganttData = await fetchData('/api/progress/gantt');
    const container = document.getElementById('gantt-chart-container');
    
    if (!ganttData || ganttData.length === 0) {
        container.innerHTML = '<p class="empty-state">暂无甘特图数据</p>';
        return;
    }
    
    renderSimpleGantt(ganttData, container);
}

function renderSimpleGantt(tasks, container) {
    const now = new Date();
    const minDate = tasks.reduce((min, task) => {
        if (!task.start) return min;
        const d = new Date(task.start);
        return d < min ? d : min;
    }, now);
    const maxDate = tasks.reduce((max, task) => {
        if (!task.end) return max;
        const d = new Date(task.end);
        return d > max ? d : max;
    }, now);
    
    const totalDays = Math.max(1, Math.ceil((maxDate - minDate) / (1000 * 60 * 60 * 24)));
    
    container.innerHTML = `
        <div class="gantt-chart">
            <div class="gantt-header">
                <div class="gantt-row">
                    <div class="gantt-label">任务名称</div>
                    <div class="gantt-timeline" style="grid-template-columns: repeat(${totalDays}, 1fr);">
                        ${Array.from({length: totalDays}, (_, i) => {
                            const d = new Date(minDate);
                            d.setDate(d.getDate() + i);
                            return `<div class="gantt-day">${d.getDate()}/${d.getMonth() + 1}</div>`;
                        }).join('')}
                    </div>
                </div>
            </div>
            <div class="gantt-body">
                ${tasks.map(task => {
                    const startPos = task.start ? Math.max(0, Math.floor((new Date(task.start) - minDate) / (1000 * 60 * 60 * 24))) : 0;
                    const endPos = task.end ? Math.ceil((new Date(task.end) - minDate) / (1000 * 60 * 60 * 24)) : totalDays;
                    const duration = Math.max(1, endPos - startPos);
                    const progressWidth = (task.progress / 100) * 100;
                    
                    return `
                        <div class="gantt-row">
                            <div class="gantt-label" title="${task.task_name}">
                                <span class="task-name-short">${task.task_name.length > 15 ? task.task_name.substring(0, 15) + '...' : task.task_name}</span>
                            </div>
                            <div class="gantt-timeline" style="grid-template-columns: repeat(${totalDays}, 1fr);">
                                <div class="gantt-bar-container" style="grid-column: ${startPos + 1} / span ${duration};">
                                    <div class="gantt-bar priority-${task.priority}" style="width: 100%;">
                                        <div class="gantt-bar-progress" style="width: ${progressWidth}%;"></div>
                                        <span class="gantt-bar-label">${task.progress}%</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    `;
                }).join('')}
            </div>
        </div>
    `;
}

async function showTaskProgressDetail() {
    const taskId = document.getElementById('task-detail-select').value;
    const container = document.getElementById('task-progress-detail-content');
    
    if (!taskId) {
        container.innerHTML = '<p class="no-task-selected">请选择一个任务查看详细进度</p>';
        return;
    }
    
    const task = await fetchData(`/api/tasks/${taskId}`);
    const progressList = await fetchData(`/api/progress/task/${taskId}`);
    
    if (!task) {
        container.innerHTML = '<p class="no-task-selected">任务不存在</p>';
        return;
    }
    
    container.innerHTML = `
        <div class="task-detail-header">
            <h4>${task.task_name}</h4>
            <div class="task-detail-meta">
                <span>状态: <span class="status-badge status-${task.status}">${getTaskStatusText(task.status)}</span></span>
                <span>进度: ${task.progress}%</span>
                <span>负责人: ${task.assigned_to || '-'}</span>
            </div>
        </div>
        <div class="task-detail-progress">
            <div class="progress-bar">
                <div class="progress-bar-fill" style="width: ${task.progress}%"></div>
            </div>
            <div class="progress-stats">
                <span>预估成本: ¥${task.estimated_cost || 0}</span>
                <span>实际成本: ¥${task.actual_cost || 0}</span>
            </div>
        </div>
        ${progressList && progressList.length > 0 ? `
            <div class="progress-history">
                <h5>进度更新历史</h5>
                ${progressList.map(p => `
                    <div class="progress-history-item">
                        <div class="progress-history-header">
                            <span class="progress-percent">${p.progress_percentage}%</span>
                            <span class="progress-date">${p.update_date ? new Date(p.update_date).toLocaleString() : '-'}</span>
                            <span class="status-badge status-${p.status}">${getTaskStatusText(p.status)}</span>
                        </div>
                        ${p.work_done ? `<div class="progress-work-done"><strong>已完成:</strong> ${p.work_done}</div>` : ''}
                        ${p.issues_encountered ? `<div class="progress-issues"><strong>问题:</strong> ${p.issues_encountered}</div>` : ''}
                        ${p.solutions ? `<div class="progress-solutions"><strong>解决方案:</strong> ${p.solutions}</div>` : ''}
                        ${p.next_steps ? `<div class="progress-next"><strong>下一步:</strong> ${p.next_steps}</div>` : ''}
                        ${p.time_spent_hours || p.cost_incurred ? `
                            <div class="progress-resources">
                                ${p.time_spent_hours ? `<span>耗时: ${p.time_spent_hours}小时</span>` : ''}
                                ${p.cost_incurred ? `<span>费用: ¥${p.cost_incurred}</span>` : ''}
                                ${p.updated_by ? `<span>更新人: ${p.updated_by}</span>` : ''}
                            </div>
                        ` : ''}
                    </div>
                `).join('')}
            </div>
        ` : '<p class="no-progress-history">暂无进度更新记录</p>'}
    `;
}

async function loadCustomers() {
    const customers = await fetchData('/api/customers');
    const tbody = document.querySelector('#customers-table tbody');
    
    if (!customers || customers.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="empty-state"><p>暂无客户数据</p><button class="btn btn-primary" onclick="openCustomerModal()">添加第一个客户</button></td></tr>';
        return;
    }
    
    tbody.innerHTML = customers.map(customer => `
        <tr>
            <td>${customer.id}</td>
            <td>${customer.name}</td>
            <td>${customer.phone}</td>
            <td>${customer.email || '-'}</td>
            <td>${customer.wedding_date || '-'}</td>
            <td>${customer.budget ? '¥' + customer.budget : '-'}</td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="editCustomer(${customer.id})">编辑</button>
                    <button class="btn btn-danger" onclick="deleteCustomer(${customer.id})">删除</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function editCustomer(id) {
    const customer = await fetchData(`/api/customers/${id}`);
    if (!customer) return;
    
    document.getElementById('customer-modal-title').textContent = '编辑客户';
    document.getElementById('customer-id').value = customer.id;
    document.getElementById('customer-name').value = customer.name || '';
    document.getElementById('customer-phone').value = customer.phone || '';
    document.getElementById('customer-email').value = customer.email || '';
    document.getElementById('customer-wedding-date').value = customer.wedding_date || '';
    document.getElementById('customer-address').value = customer.address || '';
    document.getElementById('customer-wedding-venue').value = customer.wedding_venue || '';
    document.getElementById('customer-guest-count').value = customer.guest_count || '';
    document.getElementById('customer-budget').value = customer.budget || '';
    document.getElementById('customer-notes').value = customer.notes || '';
    
    openModal('customer-modal');
}

async function deleteCustomer(id) {
    if (!confirm('确定要删除此客户吗？')) return;
    
    const result = await fetchData(`/api/customers/${id}`, 'DELETE');
    if (result) {
        alert('客户删除成功！');
        loadCustomers();
        loadDashboardData();
    }
}

async function loadDemands() {
    const demands = await fetchData('/api/demands');
    const tbody = document.querySelector('#demands-table tbody');
    
    if (!demands || demands.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state"><p>暂无需求数据</p><button class="btn btn-primary" onclick="openDemandModal()">添加第一个需求</button></td></tr>';
        return;
    }
    
    tbody.innerHTML = demands.map(demand => `
        <tr>
            <td>${demand.id}</td>
            <td>${demand.customer_name || '-'}</td>
            <td>${demand.wedding_style || '-'}</td>
            <td>${demand.color_theme || '-'}</td>
            <td><span class="status-badge status-${demand.status}">${getStatusText(demand.status)}</span></td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="editDemand(${demand.id})">编辑</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function editDemand(id) {
    const demand = await fetchData(`/api/demands/${id}`);
    if (!demand) return;
    
    document.getElementById('demand-modal-title').textContent = '编辑需求';
    document.getElementById('demand-id').value = demand.id;
    document.getElementById('demand-customer').value = demand.customer_id || '';
    document.getElementById('demand-style').value = demand.wedding_style || '';
    document.getElementById('demand-color').value = demand.color_theme || '';
    document.getElementById('demand-ceremony').value = demand.ceremony_location || '';
    document.getElementById('demand-reception').value = demand.reception_location || '';
    document.getElementById('demand-photography').value = demand.photography_style || '';
    document.getElementById('demand-music').value = demand.music_preferences || '';
    document.getElementById('demand-catering').value = demand.catering_requirements || '';
    document.getElementById('demand-special').value = demand.special_requests || '';
    document.getElementById('demand-status').value = demand.status || 'pending';
    
    openModal('demand-modal');
}

async function loadPlans() {
    const plans = await fetchData('/api/plans');
    const tbody = document.querySelector('#plans-table tbody');
    
    if (!plans || plans.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="empty-state"><p>暂无方案数据</p><button class="btn btn-primary" onclick="openPlanModal()">创建第一个方案</button></td></tr>';
        return;
    }
    
    tbody.innerHTML = plans.map(plan => `
        <tr>
            <td>${plan.id}</td>
            <td>${plan.customer_name || '-'}</td>
            <td>${plan.plan_name}</td>
            <td>¥${plan.total_price.toFixed(2)}</td>
            <td>¥${(plan.discount || 0).toFixed(2)}</td>
            <td>¥${plan.final_price.toFixed(2)}</td>
            <td><span class="status-badge status-${plan.status}">${getPlanStatusText(plan.status)}</span></td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="editPlan(${plan.id})">编辑</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function editPlan(id) {
    const plan = await fetchData(`/api/plans/${id}`);
    if (!plan) return;
    
    document.getElementById('plan-modal-title').textContent = '编辑方案';
    document.getElementById('plan-id').value = plan.id;
    document.getElementById('plan-customer').value = plan.customer_id || '';
    document.getElementById('plan-name').value = plan.plan_name || '';
    document.getElementById('plan-description').value = plan.description || '';
    document.getElementById('plan-ceremony').value = plan.ceremony_details || '';
    document.getElementById('plan-reception').value = plan.reception_details || '';
    document.getElementById('plan-photography').value = plan.photography_details || '';
    document.getElementById('plan-music').value = plan.music_details || '';
    document.getElementById('plan-catering').value = plan.catering_details || '';
    document.getElementById('plan-decoration').value = plan.decoration_details || '';
    document.getElementById('plan-transportation').value = plan.transportation_details || '';
    document.getElementById('plan-other').value = plan.other_services || '';
    document.getElementById('plan-total-price').value = plan.total_price || '';
    document.getElementById('plan-discount').value = plan.discount || 0;
    document.getElementById('plan-status').value = plan.status || 'draft';
    
    openModal('plan-modal');
}

async function loadContracts() {
    const contracts = await fetchData('/api/contracts');
    const tbody = document.querySelector('#contracts-table tbody');
    
    if (!contracts || contracts.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="empty-state"><p>暂无合同数据</p><button class="btn btn-primary" onclick="openContractModal()">创建第一个合同</button></td></tr>';
        return;
    }
    
    tbody.innerHTML = contracts.map(contract => `
        <tr>
            <td>${contract.id}</td>
            <td>${contract.contract_number}</td>
            <td>${contract.customer_name || '-'}</td>
            <td>${contract.signing_date || '-'}</td>
            <td>¥${contract.total_amount.toFixed(2)}</td>
            <td>¥${(contract.deposit_amount || 0).toFixed(2)}</td>
            <td><span class="status-badge status-${contract.status}">${getContractStatusText(contract.status)}</span></td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="editContract(${contract.id})">编辑</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function editContract(id) {
    const contract = await fetchData(`/api/contracts/${id}`);
    if (!contract) return;
    
    document.getElementById('contract-modal-title').textContent = '编辑合同';
    document.getElementById('contract-id').value = contract.id;
    document.getElementById('contract-customer').value = contract.customer_id || '';
    document.getElementById('contract-plan').value = contract.plan_id || '';
    document.getElementById('contract-number').value = contract.contract_number || '';
    document.getElementById('contract-signing-date').value = contract.signing_date || '';
    document.getElementById('contract-start-date').value = contract.start_date || '';
    document.getElementById('contract-end-date').value = contract.end_date || '';
    document.getElementById('contract-total-amount').value = contract.total_amount || '';
    document.getElementById('contract-deposit').value = contract.deposit_amount || 0;
    document.getElementById('contract-payment-terms').value = contract.payment_terms || '';
    document.getElementById('contract-terms').value = contract.terms_and_conditions || '';
    document.getElementById('contract-agreements').value = contract.special_agreements || '';
    document.getElementById('contract-customer-signature').value = contract.customer_signature ? 'true' : 'false';
    document.getElementById('contract-company-signature').value = contract.company_signature ? 'true' : 'false';
    document.getElementById('contract-status').value = contract.status || 'draft';
    
    openModal('contract-modal');
}

async function loadTasks() {
    const tasks = await fetchData('/api/tasks');
    const tbody = document.querySelector('#tasks-table tbody');
    
    if (!tasks || tasks.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="empty-state"><p>暂无任务数据</p><button class="btn btn-primary" onclick="openTaskModal()">创建第一个任务</button></td></tr>';
        return;
    }
    
    renderTaskTable(tasks, tbody);
}

async function editTask(id) {
    const task = await fetchData(`/api/tasks/${id}`);
    if (!task) return;
    
    document.getElementById('task-modal-title').textContent = '编辑任务';
    document.getElementById('task-id').value = task.id;
    document.getElementById('task-customer').value = task.customer_id || '';
    document.getElementById('task-contract').value = task.contract_id || '';
    document.getElementById('task-milestone').value = task.milestone_id || '';
    document.getElementById('task-name').value = task.task_name || '';
    document.getElementById('task-description').value = task.description || '';
    document.getElementById('task-category').value = task.category || '';
    document.getElementById('task-assigned').value = task.assigned_to || '';
    document.getElementById('task-priority').value = task.priority || 'medium';
    document.getElementById('task-start-date').value = task.start_date || '';
    document.getElementById('task-due-date').value = task.due_date || '';
    document.getElementById('task-estimated-cost').value = task.estimated_cost || 0;
    document.getElementById('task-actual-cost').value = task.actual_cost || 0;
    document.getElementById('task-progress').value = task.progress || 0;
    document.getElementById('task-status').value = task.status || 'pending';
    document.getElementById('task-dependencies').value = task.dependencies || '';
    document.getElementById('task-notes').value = task.notes || '';
    
    openModal('task-modal');
}

async function loadProgress() {
    const progressList = await fetchData('/api/progress');
    const tbody = document.querySelector('#progress-table tbody');
    
    if (!progressList || progressList.length === 0) {
        tbody.innerHTML = '<tr><td colspan="10" class="empty-state"><p>暂无进度更新数据</p><button class="btn btn-primary" onclick="openProgressModal()">添加第一个进度更新</button></td></tr>';
        return;
    }
    
    renderProgressTable(progressList, tbody);
}

async function loadPayments() {
    const payments = await fetchData('/api/payments');
    const tbody = document.querySelector('#payments-table tbody');
    
    if (!payments || payments.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="empty-state"><p>暂无支付数据</p><button class="btn btn-primary" onclick="openPaymentModal()">添加第一个支付</button></td></tr>';
        return;
    }
    
    tbody.innerHTML = payments.map(payment => `
        <tr>
            <td>${payment.id}</td>
            <td>${payment.payment_number}</td>
            <td>${payment.customer_name || '-'}</td>
            <td>${getPaymentTypeText(payment.payment_type)}</td>
            <td>¥${payment.amount.toFixed(2)}</td>
            <td>${payment.payment_date || '-'}</td>
            <td><span class="status-badge status-${payment.status}">${getPaymentStatusText(payment.status)}</span></td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-secondary" onclick="editPayment(${payment.id})">编辑</button>
                </div>
            </td>
        </tr>
    `).join('');
}

async function editPayment(id) {
    const payment = await fetchData(`/api/payments/${id}`);
    if (!payment) return;
    
    document.getElementById('payment-modal-title').textContent = '编辑支付';
    document.getElementById('payment-id').value = payment.id;
    document.getElementById('payment-customer').value = payment.customer_id || '';
    document.getElementById('payment-contract').value = payment.contract_id || '';
    document.getElementById('payment-number').value = payment.payment_number || '';
    document.getElementById('payment-type').value = payment.payment_type || 'balance';
    document.getElementById('payment-amount').value = payment.amount || '';
    document.getElementById('payment-date').value = payment.payment_date || '';
    document.getElementById('payment-method').value = payment.payment_method || 'bank';
    document.getElementById('payment-reference').value = payment.reference_number || '';
    document.getElementById('payment-description').value = payment.description || '';
    document.getElementById('payment-status').value = payment.status || 'pending';
    document.getElementById('payment-notes').value = payment.notes || '';
    
    openModal('payment-modal');
}

async function loadCustomersForSelect(selectId) {
    const customers = await fetchData('/api/customers');
    const select = document.getElementById(selectId);
    if (!select) return;
    
    if (!customers || customers.length === 0) return;
    
    const currentValue = select.value;
    select.innerHTML = '<option value="">请选择客户</option>' + 
        customers.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
    select.value = currentValue;
}

async function loadPlansForSelect(selectId) {
    const plans = await fetchData('/api/plans');
    const select = document.getElementById(selectId);
    if (!select) return;
    
    if (!plans || plans.length === 0) return;
    
    const currentValue = select.value;
    select.innerHTML = '<option value="">请选择方案</option>' + 
        plans.map(p => `<option value="${p.id}">${p.plan_name}</option>`).join('');
    select.value = currentValue;
}

async function loadContractsForSelect(selectId) {
    const contracts = await fetchData('/api/contracts');
    const select = document.getElementById(selectId);
    if (!select) return;
    
    if (!contracts || contracts.length === 0) return;
    
    const currentValue = select.value;
    select.innerHTML = '<option value="">请选择合同</option>' + 
        contracts.map(c => `<option value="${c.id}">${c.contract_number}</option>`).join('');
    select.value = currentValue;
}

async function loadTasksForSelect(selectId) {
    const tasks = await fetchData('/api/tasks');
    const select = document.getElementById(selectId);
    if (!select) return;
    
    if (!tasks || tasks.length === 0) return;
    
    const currentValue = select.value;
    select.innerHTML = '<option value="">请选择任务</option>' + 
        tasks.map(t => `<option value="${t.id}">${t.task_name}</option>`).join('');
    select.value = currentValue;
}

function getStatusText(status) {
    const statusMap = {
        'pending': '待处理',
        'active': '处理中',
        'completed': '已完成',
        'cancelled': '已取消'
    };
    return statusMap[status] || status;
}

function getPlanStatusText(status) {
    const statusMap = {
        'draft': '草稿',
        'submitted': '已提交',
        'approved': '已确认',
        'rejected': '已拒绝'
    };
    return statusMap[status] || status;
}

function getContractStatusText(status) {
    const statusMap = {
        'draft': '草稿',
        'pending': '待签署',
        'signed': '已签署',
        'active': '执行中',
        'completed': '已完成',
        'terminated': '已终止'
    };
    return statusMap[status] || status;
}

function getTaskStatusText(status) {
    const statusMap = {
        'pending': '待开始',
        'in_progress': '进行中',
        'completed': '已完成',
        'cancelled': '已取消',
        'blocked': '受阻',
        'delayed': '延迟'
    };
    return statusMap[status] || status;
}

function getPriorityText(priority) {
    const priorityMap = {
        'low': '低',
        'medium': '中',
        'high': '高',
        'urgent': '紧急'
    };
    return priorityMap[priority] || priority;
}

function getPaymentTypeText(type) {
    const typeMap = {
        'deposit': '定金',
        'installment': '分期款',
        'balance': '尾款',
        'refund': '退款'
    };
    return typeMap[type] || type;
}

function getPaymentStatusText(status) {
    const statusMap = {
        'pending': '待支付',
        'paid': '已支付',
        'refunded': '已退款',
        'cancelled': '已取消'
    };
    return statusMap[status] || status;
}

function getMilestoneStageText(stage) {
    const stageMap = {
        'pre_wedding': '婚礼前期',
        'wedding_day': '婚礼当天',
        'post_wedding': '婚礼后期'
    };
    return stageMap[stage] || '未设置';
}

function getMilestoneImportanceText(importance) {
    const importanceMap = {
        'low': '低',
        'medium': '中',
        'high': '高',
        'critical': '关键'
    };
    return importanceMap[importance] || '中';
}

function getCommunicationTypeText(type) {
    const typeMap = {
        'phone': '电话',
        'email': '邮件',
        'meeting': '会议',
        'chat': '即时聊天',
        'other': '其他'
    };
    return typeMap[type] || type;
}

function initializeModals() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.addEventListener('click', function(e) {
            if (e.target === this) {
                closeModal(this.id);
            }
        });
    });
    
    document.getElementById('customer-form').addEventListener('submit', handleCustomerSubmit);
    document.getElementById('demand-form').addEventListener('submit', handleDemandSubmit);
    document.getElementById('plan-form').addEventListener('submit', handlePlanSubmit);
    document.getElementById('contract-form').addEventListener('submit', handleContractSubmit);
    document.getElementById('milestone-form').addEventListener('submit', handleMilestoneSubmit);
    document.getElementById('task-form').addEventListener('submit', handleTaskSubmit);
    document.getElementById('progress-form').addEventListener('submit', handleProgressSubmit);
    document.getElementById('communication-form').addEventListener('submit', handleCommunicationSubmit);
    document.getElementById('payment-form').addEventListener('submit', handlePaymentSubmit);
}

function openModal(modalId) {
    document.getElementById(modalId).classList.add('show');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('show');
    const form = document.querySelector(`#${modalId} form`);
    if (form) form.reset();
}

function openCustomerModal() {
    document.getElementById('customer-modal-title').textContent = '添加新客户';
    document.getElementById('customer-id').value = '';
    openModal('customer-modal');
}

function openDemandModal() {
    document.getElementById('demand-modal-title').textContent = '添加新需求';
    document.getElementById('demand-id').value = '';
    loadCustomersForSelect('demand-customer');
    openModal('demand-modal');
}

function openPlanModal() {
    document.getElementById('plan-modal-title').textContent = '创建新方案';
    document.getElementById('plan-id').value = '';
    loadCustomersForSelect('plan-customer');
    openModal('plan-modal');
}

function openContractModal() {
    document.getElementById('contract-modal-title').textContent = '创建新合同';
    document.getElementById('contract-id').value = '';
    loadCustomersForSelect('contract-customer');
    loadPlansForSelect('contract-plan');
    openModal('contract-modal');
}

function openMilestoneModal() {
    document.getElementById('milestone-modal-title').textContent = '创建新里程碑';
    document.getElementById('milestone-id').value = '';
    loadCustomersForSelect('milestone-customer');
    loadContractsForSelect('milestone-contract');
    openModal('milestone-modal');
}

function openTaskModal() {
    document.getElementById('task-modal-title').textContent = '创建新任务';
    document.getElementById('task-id').value = '';
    loadCustomersForSelect('task-customer');
    loadContractsForSelect('task-contract');
    loadMilestonesForSelect('task-milestone');
    openModal('task-modal');
}

function openProgressModal() {
    document.getElementById('progress-modal-title').textContent = '添加进度更新';
    document.getElementById('progress-id').value = '';
    loadTasksForSelect('progress-task');
    openModal('progress-modal');
}

function openCommunicationModal() {
    document.getElementById('communication-modal-title').textContent = '添加通信记录';
    document.getElementById('communication-id').value = '';
    loadCustomersForSelect('communication-customer');
    loadTasksForSelect('communication-task');
    loadContractsForSelect('communication-contract');
    openModal('communication-modal');
}

function openPaymentModal() {
    document.getElementById('payment-modal-title').textContent = '添加新支付';
    document.getElementById('payment-id').value = '';
    loadCustomersForSelect('payment-customer');
    loadContractsForSelect('payment-contract');
    openModal('payment-modal');
}

async function handleCustomerSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('customer-id').value;
    const data = {
        name: document.getElementById('customer-name').value,
        phone: document.getElementById('customer-phone').value,
        email: document.getElementById('customer-email').value,
        address: document.getElementById('customer-address').value,
        wedding_date: document.getElementById('customer-wedding-date').value || null,
        wedding_venue: document.getElementById('customer-wedding-venue').value,
        guest_count: parseInt(document.getElementById('customer-guest-count').value) || null,
        budget: parseFloat(document.getElementById('customer-budget').value) || null,
        notes: document.getElementById('customer-notes').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/customers/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/customers', 'POST', data);
    }
    
    if (result) {
        alert(id ? '客户更新成功！' : '客户创建成功！');
        closeModal('customer-modal');
        loadCustomers();
        loadDashboardData();
    }
}

async function handleDemandSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('demand-id').value;
    const data = {
        customer_id: parseInt(document.getElementById('demand-customer').value),
        wedding_style: document.getElementById('demand-style').value,
        color_theme: document.getElementById('demand-color').value,
        ceremony_location: document.getElementById('demand-ceremony').value,
        reception_location: document.getElementById('demand-reception').value,
        photography_style: document.getElementById('demand-photography').value,
        music_preferences: document.getElementById('demand-music').value,
        catering_requirements: document.getElementById('demand-catering').value,
        special_requests: document.getElementById('demand-special').value,
        status: document.getElementById('demand-status').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/demands/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/demands', 'POST', data);
    }
    
    if (result) {
        alert(id ? '需求更新成功！' : '需求创建成功！');
        closeModal('demand-modal');
        loadDemands();
    }
}

async function handlePlanSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('plan-id').value;
    const totalPrice = parseFloat(document.getElementById('plan-total-price').value) || 0;
    const discount = parseFloat(document.getElementById('plan-discount').value) || 0;
    
    const data = {
        customer_id: parseInt(document.getElementById('plan-customer').value),
        plan_name: document.getElementById('plan-name').value,
        description: document.getElementById('plan-description').value,
        ceremony_details: document.getElementById('plan-ceremony').value,
        reception_details: document.getElementById('plan-reception').value,
        photography_details: document.getElementById('plan-photography').value,
        music_details: document.getElementById('plan-music').value,
        catering_details: document.getElementById('plan-catering').value,
        decoration_details: document.getElementById('plan-decoration').value,
        transportation_details: document.getElementById('plan-transportation').value,
        other_services: document.getElementById('plan-other').value,
        total_price: totalPrice,
        discount: discount,
        final_price: totalPrice - discount,
        status: document.getElementById('plan-status').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/plans/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/plans', 'POST', data);
    }
    
    if (result) {
        alert(id ? '方案更新成功！' : '方案创建成功！');
        closeModal('plan-modal');
        loadPlans();
    }
}

async function handleContractSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('contract-id').value;
    const data = {
        customer_id: parseInt(document.getElementById('contract-customer').value),
        plan_id: parseInt(document.getElementById('contract-plan').value) || null,
        contract_number: document.getElementById('contract-number').value,
        signing_date: document.getElementById('contract-signing-date').value || null,
        start_date: document.getElementById('contract-start-date').value || null,
        end_date: document.getElementById('contract-end-date').value || null,
        total_amount: parseFloat(document.getElementById('contract-total-amount').value) || 0,
        deposit_amount: parseFloat(document.getElementById('contract-deposit').value) || 0,
        payment_terms: document.getElementById('contract-payment-terms').value,
        terms_and_conditions: document.getElementById('contract-terms').value,
        special_agreements: document.getElementById('contract-agreements').value,
        customer_signature: document.getElementById('contract-customer-signature').value === 'true',
        company_signature: document.getElementById('contract-company-signature').value === 'true',
        status: document.getElementById('contract-status').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/contracts/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/contracts', 'POST', data);
    }
    
    if (result) {
        alert(id ? '合同更新成功！' : '合同创建成功！');
        closeModal('contract-modal');
        loadContracts();
        loadDashboardData();
    }
}

async function handleMilestoneSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('milestone-id').value;
    const data = {
        customer_id: parseInt(document.getElementById('milestone-customer').value),
        contract_id: parseInt(document.getElementById('milestone-contract').value) || null,
        milestone_name: document.getElementById('milestone-name').value,
        description: document.getElementById('milestone-description').value,
        stage: document.getElementById('milestone-stage').value,
        target_date: document.getElementById('milestone-target-date').value || null,
        milestone_date: document.getElementById('milestone-date').value || null,
        status: document.getElementById('milestone-status').value,
        importance: document.getElementById('milestone-importance').value,
        is_reminder_enabled: document.getElementById('milestone-reminder').value === 'true',
        reminder_days_before: parseInt(document.getElementById('milestone-reminder-days').value) || 3,
        notes: document.getElementById('milestone-notes').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/milestones/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/milestones', 'POST', data);
    }
    
    if (result) {
        alert(id ? '里程碑更新成功！' : '里程碑创建成功！');
        closeModal('milestone-modal');
        loadMilestones();
    }
}

async function handleTaskSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('task-id').value;
    const data = {
        customer_id: parseInt(document.getElementById('task-customer').value),
        contract_id: parseInt(document.getElementById('task-contract').value) || null,
        milestone_id: parseInt(document.getElementById('task-milestone').value) || null,
        task_name: document.getElementById('task-name').value,
        description: document.getElementById('task-description').value,
        category: document.getElementById('task-category').value,
        assigned_to: document.getElementById('task-assigned').value,
        priority: document.getElementById('task-priority').value,
        start_date: document.getElementById('task-start-date').value || null,
        due_date: document.getElementById('task-due-date').value || null,
        status: document.getElementById('task-status').value,
        progress: parseInt(document.getElementById('task-progress').value) || 0,
        estimated_cost: parseFloat(document.getElementById('task-estimated-cost').value) || 0,
        actual_cost: parseFloat(document.getElementById('task-actual-cost').value) || 0,
        dependencies: document.getElementById('task-dependencies').value,
        notes: document.getElementById('task-notes').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/tasks/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/tasks', 'POST', data);
    }
    
    if (result) {
        alert(id ? '任务更新成功！' : '任务创建成功！');
        closeModal('task-modal');
        loadTasks();
        loadDashboardData();
        loadGanttChart();
    }
}

async function handleProgressSubmit(e) {
    e.preventDefault();
    
    const data = {
        task_id: parseInt(document.getElementById('progress-task').value),
        progress_percentage: parseInt(document.getElementById('progress-percentage').value) || 0,
        status: document.getElementById('progress-status').value,
        description: document.getElementById('progress-description').value,
        work_done: document.getElementById('progress-work-done').value,
        issues_encountered: document.getElementById('progress-issues').value,
        solutions: document.getElementById('progress-solutions').value,
        risks: document.getElementById('progress-risks').value,
        mitigation_measures: document.getElementById('progress-mitigation').value,
        next_steps: document.getElementById('progress-next').value,
        resources_used: document.getElementById('progress-resources').value,
        time_spent_hours: parseFloat(document.getElementById('progress-time-spent').value) || 0,
        cost_incurred: parseFloat(document.getElementById('progress-cost').value) || 0,
        updated_by: document.getElementById('progress-updated').value,
        verified_by: document.getElementById('progress-verified').value,
        verification_date: document.getElementById('progress-verification-date').value || null
    };
    
    const result = await fetchData('/api/progress', 'POST', data);
    
    if (result) {
        alert('进度更新成功！');
        closeModal('progress-modal');
        loadProgress();
        loadTasks();
        loadDashboardData();
        const taskDetailSelect = document.getElementById('task-detail-select');
        if (taskDetailSelect && taskDetailSelect.value) {
            showTaskProgressDetail();
        }
    }
}

async function handleCommunicationSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('communication-id').value;
    const data = {
        customer_id: parseInt(document.getElementById('communication-customer').value),
        task_id: parseInt(document.getElementById('communication-task').value) || null,
        contract_id: parseInt(document.getElementById('communication-contract').value) || null,
        communication_type: document.getElementById('communication-type').value,
        subject: document.getElementById('communication-subject').value,
        content: document.getElementById('communication-content').value,
        sender: document.getElementById('communication-sender').value,
        receiver: document.getElementById('communication-receiver').value,
        communication_date: document.getElementById('communication-date').value || null,
        is_important: document.getElementById('communication-important').value === 'true',
        attachments: document.getElementById('communication-attachments').value,
        related_changes: document.getElementById('communication-changes').value,
        next_follow_up: document.getElementById('communication-follow-up').value || null,
        notes: document.getElementById('communication-notes').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/communications/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/communications', 'POST', data);
    }
    
    if (result) {
        alert(id ? '通信记录更新成功！' : '通信记录创建成功！');
        closeModal('communication-modal');
        loadCommunications();
    }
}

async function handlePaymentSubmit(e) {
    e.preventDefault();
    
    const id = document.getElementById('payment-id').value;
    const data = {
        customer_id: parseInt(document.getElementById('payment-customer').value),
        contract_id: parseInt(document.getElementById('payment-contract').value) || null,
        payment_number: document.getElementById('payment-number').value,
        payment_type: document.getElementById('payment-type').value,
        payment_date: document.getElementById('payment-date').value || null,
        amount: parseFloat(document.getElementById('payment-amount').value) || 0,
        payment_method: document.getElementById('payment-method').value,
        reference_number: document.getElementById('payment-reference').value,
        description: document.getElementById('payment-description').value,
        status: document.getElementById('payment-status').value,
        notes: document.getElementById('payment-notes').value
    };
    
    let result;
    if (id) {
        result = await fetchData(`/api/payments/${id}`, 'PUT', data);
    } else {
        result = await fetchData('/api/payments', 'POST', data);
    }
    
    if (result) {
        alert(id ? '支付更新成功！' : '支付创建成功！');
        closeModal('payment-modal');
        loadPayments();
        loadDashboardData();
    }
}
