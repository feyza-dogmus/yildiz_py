# yildiz_py

Turtlesim kaplumbağasıyla 5 köşeli yıldız çizen ROS 2 paketi.

## Derleme
    cd ~/ros2_ws
    colcon build --packages-select yildiz_py
    source install/setup.bash

## Çalıştırma
Terminal 1:

    ros2 run turtlesim turtlesim_node

Terminal 2:

    ros2 run yildiz_py yildiz
    # farklı kenar uzunluğu:
    ros2 run yildiz_py yildiz --ros-args -p kenar:=3.0

## Ne yapar?
1. (3.0, 3.0) noktasına gider, yönü 0° yapar
2. /clear servisini çağırır
3. 5 kez `kenar` (varsayılan 4.0) ileri gidip 144° sola döner

