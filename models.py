import json
import os
import uuid
from datetime import datetime, timedelta

CATEGORIES = ['电动工具', '手动工具', '测量工具', '园艺工具', '其他']
CONDITIONS = ['全新', '良好', '一般', '较差']
RETURN_CONDITIONS = CONDITIONS + ['损坏']

DATA_FILE = os.path.expanduser('~/.tool_share.json')


def load_data():
    default_data = {'tools': [], 'borrow_records': []}
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                default_data.update(data)
            except json.JSONDecodeError:
                pass
    return default_data


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_id():
    return str(uuid.uuid4())[:8]


def get_current_time():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


class ToolManager:
    def __init__(self):
        self.data = load_data()

    def add_tool(self, name, category, condition, value):
        if category not in CATEGORIES:
            raise ValueError(f'类别必须是: {", ".join(CATEGORIES)}')
        if condition not in CONDITIONS:
            raise ValueError(f'状态必须是: {", ".join(CONDITIONS)}')
        
        tool = {
            'id': generate_id(),
            'name': name,
            'category': category,
            'condition': condition,
            'value': value,
            'status': 'available',
            'borrower': None,
            'phone': None,
            'borrow_time': None,
            'due_time': None,
            'created_at': get_current_time()
        }
        self.data['tools'].append(tool)
        save_data(self.data)
        return tool

    def borrow_tool(self, tool_id, borrower, phone, days):
        tool = self._find_tool(tool_id)
        if not tool:
            raise ValueError(f'未找到ID为 {tool_id} 的工具')
        if tool['status'] != 'available':
            raise ValueError(f'该工具当前不可借用')
        
        borrow_time = datetime.now()
        due_time = borrow_time + timedelta(days=days)
        
        tool['status'] = 'borrowed'
        tool['borrower'] = borrower
        tool['phone'] = phone
        tool['borrow_time'] = borrow_time.strftime('%Y-%m-%d %H:%M:%S')
        tool['due_time'] = due_time.strftime('%Y-%m-%d %H:%M:%S')
        
        record = {
            'tool_id': tool_id,
            'tool_name': tool['name'],
            'borrower': borrower,
            'phone': phone,
            'borrow_time': tool['borrow_time'],
            'due_time': tool['due_time'],
            'return_time': None,
            'return_condition': None,
            'notes': None
        }
        self.data['borrow_records'].append(record)
        save_data(self.data)
        return tool

    def return_tool(self, tool_id, condition, notes=''):
        if condition not in RETURN_CONDITIONS:
            raise ValueError(f'归还状态必须是: {", ".join(RETURN_CONDITIONS)}')
        
        tool = self._find_tool(tool_id)
        if not tool:
            raise ValueError(f'未找到ID为 {tool_id} 的工具')
        if tool['status'] != 'borrowed':
            raise ValueError(f'该工具当前未被借出')
        
        return_time = get_current_time()
        tool['status'] = 'available'
        tool['borrower'] = None
        tool['phone'] = None
        tool['borrow_time'] = None
        tool['due_time'] = None
        if condition == '损坏':
            tool['condition'] = '较差'
        else:
            tool['condition'] = condition
        
        for record in self.data['borrow_records']:
            if (record['tool_id'] == tool_id and 
                record['return_time'] is None):
                record['return_time'] = return_time
                record['return_condition'] = condition
                record['notes'] = notes
                break
        
        save_data(self.data)
        return tool

    def get_overdue_tools(self):
        now = datetime.now()
        overdue = []
        for tool in self.data['tools']:
            if tool['status'] == 'borrowed' and tool['due_time']:
                due_time = datetime.strptime(tool['due_time'], '%Y-%m-%d %H:%M:%S')
                if now > due_time:
                    overdue_days = (now - due_time).days
                    tool_copy = tool.copy()
                    tool_copy['overdue_days'] = overdue_days
                    overdue.append(tool_copy)
        return overdue

    def get_tool_history(self, tool_id):
        tool = self._find_tool(tool_id)
        if not tool:
            raise ValueError(f'未找到ID为 {tool_id} 的工具')
        
        records = [r for r in self.data['borrow_records'] if r['tool_id'] == tool_id]
        return {'tool': tool, 'records': records}

    def _find_tool(self, tool_id):
        for tool in self.data['tools']:
            if tool['id'] == tool_id:
                return tool
        return None

    def list_tools(self):
        return self.data['tools']
