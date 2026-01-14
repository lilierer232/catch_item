'''
from launch import LaunchDescription
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import generate_demo_launch

def generate_launch_description():
    # 1. 构建 MoveIt 配置
    moveit_config = MoveItConfigsBuilder(
        "openarm", 
        package_name="openarm_moveit_config"
    ).to_moveit_configs()

    # 2. 获取标准的 MoveIt demo launch 描述对象
    # 它包含了 move_group, rviz, robot_state_publisher 等
    launch_description = generate_demo_launch(moveit_config)

    # 3. 定义你自己的节点
    # 假设你的可执行文件在 setup.py/CMakeLists 中命名的名字是 joint_state_subscriber
    custom_node = Node(
        package='openarm_joint_state_pkg',
        executable='joint_state_subscriber',
        name='openarm_mujoco_sync_node',
        output='screen',
        emulate_tty=True,  # 新增：模拟终端输出，能让日志更及时显示
        # 如果你在用 MuJoCo 仿真，建议开启模拟时间
        parameters=[{'use_sim_time': True}]
    )

    # 4. 将你的节点添加到启动序列中
    launch_description.add_action(custom_node)

    return launch_description
'''
from launch import LaunchDescription
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import generate_demo_launch

def generate_launch_description():
    # 1. 构建 MoveIt 配置
    moveit_config = MoveItConfigsBuilder(
        "openarm", 
        package_name="openarm_moveit_config"
    ).to_moveit_configs()

    # 2. 获取标准的 MoveIt demo launch 描述对象（含多个 static_transform_publisher 节点）
    original_launch_description = generate_demo_launch(moveit_config)

    # 3. 过滤 static_transform_publisher 节点：只保留第一个，删除其余所有
    # 核心修改：通过节点名称（name）匹配，放弃 executable 属性，兼容所有 ROS 2 版本
    static_transform_nodes = []
    other_nodes = []
    for action in original_launch_description.describe_sub_entities():
        # 先判断是否为 Node 类型，再通过节点名称包含 "static_transform_publisher" 进行匹配
        if isinstance(action, Node):
            # 匹配 static_transform_publisher 相关节点（名称中包含该字符串，精准且兼容）
            if "static_transform_publisher" in (action.name or ""):
                static_transform_nodes.append(action)
            else:
                other_nodes.append(action)
        else:
            # 非 Node 类型的动作（如生命周期事件），直接加入其他节点列表
            other_nodes.append(action)
    
    # 4. 新建一个空的 LaunchDescription（保持规范，不修改原有对象）
    new_launch_description = LaunchDescription()

    # 5. 向新 LaunchDescription 中添加过滤后的节点
    # 先添加所有非 static_transform_publisher 节点/动作
    for action in other_nodes:
        new_launch_description.add_action(action)
    # 再添加单个 static_transform_publisher 节点（保留第一个，避免索引报错）
    if static_transform_nodes:
        new_launch_description.add_action(static_transform_nodes[0])

    # 6. 定义你自己的节点
    custom_node = Node(
        package='openarm_joint_state_pkg',
        executable='joint_state_subscriber',
        name='openarm_mujoco_sync_node',
        output='screen',
        emulate_tty=True,
        parameters=[{'use_sim_time': True}]
    )

    # 7. 将自定义节点添加到新的启动描述中
    new_launch_description.add_action(custom_node)

    return new_launch_description