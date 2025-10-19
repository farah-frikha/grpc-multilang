#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Client gRPC Python - Compatible PC et Android (Termux)
"""

import grpc
import helloworld_pb2
import helloworld_pb2_grpc
import sys
import time
from datetime import datetime

class GreeterClient:
    """Client pour le service Greeter"""
    
    def __init__(self, host='localhost:50051'):
        self.channel = grpc.insecure_channel(host)
        self.stub = helloworld_pb2_grpc.GreeterStub(self.channel)
        self.host = host
    
    def say_hello(self, name, language='fr'):
        """Appel RPC simple"""
        print(f"\n📤 Envoi de la requête SayHello...")
        
        request = helloworld_pb2.HelloRequest(
            name=name,
            language=language
        )
        
        try:
            response = self.stub.SayHello(request)
            print(f"\n✅ Réponse reçue:")
            print(f"   Message: {response.message}")
            print(f"   Langue: {response.language}")
            print(f"   Timestamp: {datetime.fromtimestamp(response.timestamp)}")
            return response
        except grpc.RpcError as e:
            print(f"❌ Erreur: {e.code()} - {e.details()}")
            return None
    
    def say_hello_stream(self, name, language='fr'):
        """Appel RPC avec streaming serveur"""
        print(f"\n📡 Connexion au streaming...")
        
        request = helloworld_pb2.HelloRequest(
            name=name,
            language=language
        )
        
        try:
            count = 0
            for response in self.stub.SayHelloStream(request):
                count += 1
                print(f"\n📨 Message {count}:")
                print(f"   {response.message}")
                print(f"   [{datetime.fromtimestamp(response.timestamp).strftime('%H:%M:%S')}]")
            
            print(f"\n✅ Streaming terminé ({count} messages reçus)")
        except grpc.RpcError as e:
            print(f"❌ Erreur de streaming: {e.code()} - {e.details()}")
    
    def say_hello_chat(self, name, language='fr'):
        """Appel RPC avec streaming bidirectionnel"""
        print(f"\n💬 Session de chat démarrée")
        print('   Tapez vos messages (tapez "exit" pour quitter)\n')
        
        def request_generator():
            """Générateur de requêtes pour le streaming"""
            while True:
                try:
                    message = input("💬 Vous: ")
                    if message.lower() == 'exit':
                        break
                    
                    yield helloworld_pb2.HelloRequest(
                        name=name,
                        language=language,
                        message=message
                    )
                except KeyboardInterrupt:
                    break
        
        try:
            responses = self.stub.SayHelloChat(request_generator())
            
            for response in responses:
                print(f"\n🤖 Serveur: {response.message}")
                print(f"   [{datetime.fromtimestamp(response.timestamp).strftime('%H:%M:%S')}]")
            
            print("\n✅ Chat terminé")
        except grpc.RpcError as e:
            print(f"❌ Erreur: {e.code()} - {e.details()}")
        except KeyboardInterrupt:
            print("\n\n⏹️  Chat interrompu")
    
    def close(self):
        """Ferme la connexion"""
        self.channel.close()

def show_menu():
    """Affiche le menu principal"""
    print('\n' + '='*50)
    print('🌍 CLIENT gRPC MULTILINGUE (Python)')
    print('='*50)
    print('1. SayHello - Message simple')
    print('2. SayHelloStream - Streaming serveur')
    print('3. SayHelloChat - Chat bidirectionnel')
    print('4. Changer la langue')
    print('5. Changer le serveur')
    print('0. Quitter')
    print('='*50)

def show_language_menu():
    """Affiche le menu de sélection de langue"""
    print('\n📚 Choisissez votre langue:')
    print('1. Français (fr)')
    print('2. English (en)')
    print('3. العربية (ar)')

def select_language():
    """Sélection de la langue"""
    show_language_menu()
    choice = input('\nVotre choix (1-3): ')
    languages = {'1': 'fr', '2': 'en', '3': 'ar'}
    lang = languages.get(choice, 'fr')
    print(f'✅ Langue sélectionnée: {lang}')
    return lang

def main():
    """Fonction principale"""
    # Configuration initiale
    server_host = input('🔗 Adresse du serveur (défaut: localhost:50051): ') or 'localhost:50051'
    
    client = GreeterClient(server_host)
    print(f'✅ Connecté à {server_host}')
    
    # Obtenir le nom et la langue
    user_name = input('👤 Entrez votre nom: ') or 'Utilisateur'
    current_language = select_language()
    
    running = True
    
    while running:
        show_menu()
        choice = input('\nVotre choix: ')
        
        try:
            if choice == '1':
                client.say_hello(user_name, current_language)
            
            elif choice == '2':
                client.say_hello_stream(user_name, current_language)
            
            elif choice == '3':
                client.say_hello_chat(user_name, current_language)
            
            elif choice == '4':
                current_language = select_language()
            
            elif choice == '5':
                client.close()
                server_host = input('🔧 Nouveau serveur (IP:PORT): ')
                client = GreeterClient(server_host)
                print(f'✅ Connecté à {server_host}')
            
            elif choice == '0':
                print('\n👋 Au revoir!')
                running = False
            
            else:
                print('❌ Choix invalide')
            
            if running and choice in ['1', '2', '3']:
                input('\nAppuyez sur Entrée pour continuer...')
        
        except KeyboardInterrupt:
            print('\n\n⏹️  Interruption utilisateur')
            running = False
        except Exception as e:
            print(f'❌ Erreur: {str(e)}')
            input('\nAppuyez sur Entrée pour continuer...')
    
    client.close()
    print('🔌 Connexion fermée')

if __name__ == '__main__':
    main()