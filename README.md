# 🌍 Application gRPC Multilingue

Application client/serveur gRPC avec support multilingue (Français, Anglais, Arabe) implémentée en **Python** (serveur) et **JavaScript/Node.js** (client).

Fonctionnalités

- ✅ **RPC Simple** : Requête-réponse basique
- ✅ **Streaming Serveur** : Le serveur envoie plusieurs messages
- ✅ **Streaming Bidirectionnel** : Chat interactif en temps réel
- ✅ **Multilingue** : Support de 3 langues (fr, en, ar)
- ✅ **Multi-plateformes** : PC local, réseau, smartphone
- ✅ **Deux langages** : Python (serveur) + JavaScript (client)

Architecture

```
┌─────────────────┐         gRPC          ┌─────────────────┐
│                 │◄─────────────────────►│                 │
│  Client         │   Port 50051          │  Serveur        │
│  (Node.js/JS)   │   Protobuf            │  (Python)       │
│                 │   HTTP/2              │                 │
└─────────────────┘                       └─────────────────┘
```

Structure du Projet

```
grpc-multilang/
├── helloworld.proto         # Définition Protocol Buffers
├── server.py                # Serveur gRPC Python
├── client.js                # Client gRPC Node.js
├── client.py                # Client gRPC Python (alternatif)
├── requirements.txt         # Dépendances Python
├── package.json             # Dépendances Node.js
├── Dockerfile               # Container Docker (bonus)
├── test-all.sh              # Tests automatisés
└── README.md                # Ce fichier
```


## 📖 Ressources

### Documentation
- [gRPC Official](https://grpc.io/)
- [Protocol Buffers](https://developers.google.com/protocol-buffers)
- [gRPC Python](https://grpc.io/docs/languages/python/)
- [gRPC Node.js](https://grpc.io/docs/languages/node/)

### Tutoriels
- [gRPC Basics](https://grpc.io/docs/what-is-grpc/introduction/)
- [gRPC Best Practices](https://grpc.io/docs/guides/performance/)
- [Error Handling](https://grpc.io/docs/guides/error/)

### Outils
- [BloomRPC](https://github.com/bloomrpc/bloomrpc) - Client GUI pour tester gRPC
- [grpcurl](https://github.com/fullstorydev/grpcurl) - CLI pour gRPC
- [Evans](https://github.com/ktr0731/evans) - REPL interactif pour gRPC


### Ajouter une nouvelle langue

1. **Modifier `server.py`:**
```python
MESSAGES = {
    # ...
    'es': {  # Espagnol
        'hello': '¡Hola {}!',
        'welcome': 'Bienvenido al servidor gRPC',
        'stream': 'Mensaje {} de {}',
        'goodbye': '¡Adiós {}!'
    }
}
```

2. **Tester:**
```bash
python server.py
# Dans un autre terminal
node client.js
# Choisir option 4 et entrer "es"
```

### Ajouter une nouvelle méthode RPC

1. **Modifier `helloworld.proto`:**
```protobuf
service Greeter {
    // ...
    rpc GetServerInfo (Empty) returns (ServerInfo) {}
}

message Empty {}

message ServerInfo {
    string version = 1;
    int32 uptime = 2;
}
```

2. **Régénérer les fichiers:**
```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. helloworld.proto
```

3. **Implémenter dans le serveur:**
```python
def GetServerInfo(self, request, context):
    return helloworld_pb2.ServerInfo(
        version="1.0.0",
        uptime=int(time.time() - start_time)
    )

