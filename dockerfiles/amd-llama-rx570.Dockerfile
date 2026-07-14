FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt update && apt install -y \
    git \
    build-essential \
    cmake \
    libssl-dev \
    curl \
    libcurl4-openssl-dev \
    libvulkan-dev \
    vulkan-tools \
    glslang-tools \
    spirv-headers \
    spirv-tools \
    glslc \
    clinfo \
    mesa-opencl-icd \
    && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/ggerganov/llama.cpp /llama.cpp

WORKDIR /llama.cpp

RUN cmake -B build \
    -DGGML_VULKAN=ON \
    -DGGML_CCACHE=OFF \
    && cmake --build build -j$(nproc)

WORKDIR /

CMD ["/bin/bash"]
