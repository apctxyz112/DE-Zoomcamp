terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "lab" {
  name = "zoomcamp-terraform-lab"
}

resource "docker_volume" "rustfs" {
  name = "zoomcamp-terraform-rustfs-data"
}

resource "docker_image" "rustfs" {
  name         = "rustfs/rustfs:1.0.7"
  keep_locally = true
}

resource "docker_container" "rustfs" {
  name  = "zoomcamp-terraform-rustfs"
  image = docker_image.rustfs.image_id

  env = [
    "RUSTFS_ACCESS_KEY=zoomcamp",
    "RUSTFS_SECRET_KEY=zoomcamp-lab-only",
    "RUSTFS_VOLUMES=/data",
    "RUSTFS_ADDRESS=:9000",
    "RUSTFS_CONSOLE_ADDRESS=:9001",
    "RUSTFS_CONSOLE_ENABLE=true",
  ]

  networks_advanced {
    name = docker_network.lab.name
  }

  volumes {
    volume_name    = docker_volume.rustfs.name
    container_path = "/data"
  }

  ports {
    internal = 9000
    external = 29000
    ip       = "127.0.0.1"
  }

  ports {
    internal = 9001
    external = 29001
    ip       = "127.0.0.1"
  }
}

output "console_url" {
  value = "http://localhost:29001"
}
