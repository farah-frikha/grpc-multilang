
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import grpc
from concurrent import futures
import time
import helloworld_pb2
import helloworld_pb2_grpc

MESSAGES = {
    'fr': {'hello': 'Bonjour {}!', 'welcome': 'Bienvenue sur le serveur gRPC', 
           'stream': 'Message {} de {}', 'goodbye': 'Au revoir {}!'},
    'en': {'hello': 'Hello {}!', 'welcome': 'Welcome to gRPC server', 
           'stream': 'Message {} from {}', 'goodbye': 'Goodbye {}!'},
    'ar': {'hello': 'مرحبا {}!', 'welcome': 'أهلا بك في خادم gRPC', 
           'stream': 'رسالة {} من {}', 'goodbye': 'مع السلامة {}!'}
}

class GreeterServicer(helloworld_pb2_grpc.GreeterServicer):
    def SayHello(self, request, context):
        lang = request.language if request.language in MESSAGES else 'en'
        name = request.name if request.name else 'Anonyme'
        print(f"[SayHello] Requête de: {name}, Langue: {lang}")
        message = MESSAGES[lang]['hello'].format(name)
        return helloworld_pb2.HelloReply(message=message, language=lang, timestamp=int(time.time()))
    
    def SayHelloStream(self, request, context):
        lang = request.language if request.language in MESSAGES else 'en'
        name = request.name if request.name else 'Anonyme'
        print(f"[SayHelloStream] Démarrage du streaming pour: {name}, Langue: {lang}")
        yield helloworld_pb2.HelloReply(message=MESSAGES[lang]['welcome'], language=lang, timestamp=int(time.time()))
        for i in range(1, 6):
            time.sleep(1)
            message = MESSAGES[lang]['stream'].format(i, name)
            yield helloworld_pb2.HelloReply(message=message, language=lang, timestamp=int(time.time()))
        time.sleep(1)
        yield helloworld_pb2.HelloReply(message=MESSAGES[lang]['goodbye'].format(name), language=lang, timestamp=int(time.time()))
    
    def SayHelloChat(self, request_iterator, context):
        print("[SayHelloChat] Session de chat démarrée")
        for request in request_iterator:
            lang = request.language if request.language in MESSAGES else 'en'
            name = request.name if request.name else 'Anonyme'
            user_msg = request.message if request.message else ''
            print(f"[Chat] Reçu de {name}: {user_msg}")
            if user_msg.lower() in ['bye', 'au revoir', 'مع السلامة']:
                response = MESSAGES[lang]['goodbye'].format(name)
            else:
                response = f"{MESSAGES[lang]['hello'].format(name)} - Vous avez dit: '{user_msg}'"
            yield helloworld_pb2.HelloReply(message=response, language=lang, timestamp=int(time.time()))

def serve(port=50051, max_workers=10):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=max_workers))
    helloworld_pb2_grpc.add_GreeterServicer_to_server(GreeterServicer(), server)
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"🚀 Serveur gRPC démarré sur le port {port}")
    print(f"📡 Écoute sur toutes les interfaces (0.0.0.0:{port})")
    print(f"🌍 Langues supportées: Français (fr), Anglais (en), Arabe (ar)")
    print(f"\nAppuyez sur Ctrl+C pour arrêter\n")
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\n⏹️  Arrêt du serveur...")
        server.stop(0)

if __name__ == '__main__':
    serve()