cmake_minimum_required(VERSION 3.18)
project(pyunity_native LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(pyunity_native SHARED
  engine.cpp
)

find_library(log-lib log)
target_link_libraries(pyunity_native ${log-lib})
