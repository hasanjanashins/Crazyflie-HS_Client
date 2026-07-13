cmake_minimum_required(VERSION 2.8.3)
project(hsclient)
find_package(catkin REQUIRED)
catkin_package()
catkin_python_setup()
install(PROGRAMS bin/hsclient bin/cfheadless
        DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION})
