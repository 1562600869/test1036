import argparse
import sys
from models import ToolManager, CATEGORIES, CONDITIONS


def print_tool(tool):
    status_text = '可借用' if tool['status'] == 'available' else '已借出'
    print(f"ID: {tool['id']}")
    print(f"名称: {tool['name']}")
    print(f"类别: {tool['category']}")
    print(f"状态: {tool['condition']}")
    print(f"押金参考: {tool['value']} 分")
    print(f"借用状态: {status_text}")
    if tool['status'] == 'borrowed':
        print(f"借用人: {tool['borrower']}")
        print(f"联系电话: {tool['phone']}")
        print(f"借出时间: {tool['borrow_time']}")
        print(f"应还时间: {tool['due_time']}")
    print()


def cmd_add(args):
    manager = ToolManager()
    try:
        tool = manager.add_tool(
            name=args.name,
            category=args.category,
            condition=args.condition,
            value=args.value
        )
        print("工具添加成功！")
        print_tool(tool)
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_borrow(args):
    manager = ToolManager()
    try:
        tool = manager.borrow_tool(
            tool_id=args.id,
            borrower=args.borrower,
            phone=args.phone,
            days=args.days
        )
        print("借出成功！")
        print_tool(tool)
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_return(args):
    manager = ToolManager()
    try:
        tool = manager.return_tool(
            tool_id=args.id,
            condition=args.condition,
            notes=args.notes
        )
        print("归还成功！")
        print_tool(tool)
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_overdue(args):
    manager = ToolManager()
    overdue_tools = manager.get_overdue_tools()
    
    if not overdue_tools:
        print("没有逾期未还的工具")
        return
    
    print(f"找到 {len(overdue_tools)} 件逾期工具：\n")
    for tool in overdue_tools:
        print(f"逾期 {tool['overdue_days']} 天")
        print_tool(tool)


def cmd_history(args):
    manager = ToolManager()
    try:
        result = manager.get_tool_history(args.id)
        tool = result['tool']
        records = result['records']
        
        print("工具信息：")
        print_tool(tool)
        
        if not records:
            print("该工具暂无借还记录")
            return
        
        print(f"借还历史（共 {len(records)} 条）：")
        print("-" * 60)
        for i, record in enumerate(records, 1):
            print(f"\n记录 {i}:")
            print(f"  借用人: {record['borrower']}")
            print(f"  联系电话: {record['phone']}")
            print(f"  借出时间: {record['borrow_time']}")
            print(f"  应还时间: {record['due_time']}")
            if record['return_time']:
                print(f"  归还时间: {record['return_time']}")
                print(f"  归还状态: {record['return_condition']}")
                if record['notes']:
                    print(f"  备注: {record['notes']}")
            else:
                print("  状态: 借用中")
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_list(args):
    manager = ToolManager()
    tools = manager.list_tools()
    
    if not tools:
        print("暂无工具")
        return
    
    print(f"工具列表（共 {len(tools)} 件）：\n")
    for tool in tools:
        print_tool(tool)


def main():
    parser = argparse.ArgumentParser(description='共享工具管理系统')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    add_parser = subparsers.add_parser('add', help='添加新工具')
    add_parser.add_argument('name', help='工具名称')
    add_parser.add_argument('--category', required=True, choices=CATEGORIES,
                          help=f'工具类别: {", ".join(CATEGORIES)}')
    add_parser.add_argument('--condition', required=True, choices=CONDITIONS,
                          help=f'工具状态: {", ".join(CONDITIONS)}')
    add_parser.add_argument('--value', required=True, type=int,
                          help='押金参考分数（整数）')
    
    borrow_parser = subparsers.add_parser('borrow', help='借出工具')
    borrow_parser.add_argument('id', help='工具ID')
    borrow_parser.add_argument('--borrower', required=True, help='借用人姓名')
    borrow_parser.add_argument('--phone', required=True, help='联系电话')
    borrow_parser.add_argument('--days', required=True, type=int, help='借用天数')
    
    return_parser = subparsers.add_parser('return', help='归还工具')
    return_parser.add_argument('id', help='工具ID')
    return_parser.add_argument('--condition', required=True,
                               choices=['全新', '良好', '一般', '较差', '损坏'],
                               help='归还时的状态')
    return_parser.add_argument('--notes', default='', help='备注信息')
    
    subparsers.add_parser('overdue', help='查看逾期未还的工具')
    
    history_parser = subparsers.add_parser('history', help='查看工具借还历史')
    history_parser.add_argument('id', help='工具ID')
    
    subparsers.add_parser('list', help='列出所有工具')
    
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        sys.exit(1)
    
    commands = {
        'add': cmd_add,
        'borrow': cmd_borrow,
        'return': cmd_return,
        'overdue': cmd_overdue,
        'history': cmd_history,
        'list': cmd_list
    }
    
    commands[args.command](args)


if __name__ == '__main__':
    main()
