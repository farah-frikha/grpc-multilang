#!/usr/bin/env node
const grpc = require('@grpc/grpc-js');
const protoLoader = require('@grpc/proto-loader');
const readline = require('readline');

const PROTO_PATH = './helloworld.proto';
const packageDefinition = protoLoader.loadSync(PROTO_PATH, {
  keepCase: true,
  longs: String,
  enums: String,
  defaults: true,
  oneofs: true
});

const helloworld = grpc.loadPackageDefinition(packageDefinition).helloworld;
const SERVER_HOST = process.env.GRPC_SERVER || 'localhost:50051';
const client = new helloworld.Greeter(SERVER_HOST, grpc.credentials.createInsecure());

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

let currentLanguage = 'fr';
let userName = '';

function showMenu() {
  console.log('\n' + '='.repeat(50));
  console.log('🌍 CLIENT gRPC MULTILINGUE');
  console.log('='.repeat(50));
  console.log('1. SayHello - Message simple');
  console.log('2. SayHelloStream - Streaming serveur');
  console.log('3. SayHelloChat - Chat bidirectionnel');
  console.log('4. Changer la langue');
  console.log('5. Changer le serveur');
  console.log('0. Quitter');
  console.log('='.repeat(50));
}

function showLanguageMenu() {
  console.log('\n📚 Choisissez votre langue:');
  console.log('1. Français (fr)');
  console.log('2. English (en)');
  console.log('3. العربية (ar)');
}

function sayHello(name, language) {
  return new Promise((resolve, reject) => {
    const request = { name, language };
    console.log(`\n📤 Envoi de la requête...`);
    
    client.SayHello(request, (error, response) => {
      if (error) {
        console.error('❌ Erreur:', error.message);
        reject(error);
      } else {
        console.log('\n✅ Réponse reçue:');
        console.log(`   Message: ${response.message}`);
        console.log(`   Langue: ${response.language}`);
        console.log(`   Timestamp: ${new Date(response.timestamp * 1000).toLocaleString()}`);
        resolve(response);
      }
    });
  });
}

function sayHelloStream(name, language) {
  return new Promise((resolve, reject) => {
    const request = { name, language };
    console.log(`\n📡 Connexion au streaming...`);
    
    const stream = client.SayHelloStream(request);
    let messageCount = 0;
    
    stream.on('data', (response) => {
      messageCount++;
      console.log(`\n📨 Message ${messageCount}:`);
      console.log(`   ${response.message}`);
      console.log(`   [${new Date(response.timestamp * 1000).toLocaleTimeString()}]`);
    });
    
    stream.on('end', () => {
      console.log(`\n✅ Streaming terminé (${messageCount} messages reçus)`);
      resolve();
    });
    
    stream.on('error', (error) => {
      console.error('❌ Erreur de streaming:', error.message);
      reject(error);
    });
  });
}

function sayHelloChat(name, language) {
  return new Promise((resolve, reject) => {
    console.log(`\n💬 Session de chat démarrée`);
    console.log('   Tapez vos messages (tapez "exit" pour quitter)\n');
    
    const stream = client.SayHelloChat();
    
    stream.on('data', (response) => {
      console.log(`\n🤖 Serveur: ${response.message}`);
      console.log(`   [${new Date(response.timestamp * 1000).toLocaleTimeString()}]`);
      process.stdout.write('\n💬 Vous: ');
    });
    
    stream.on('end', () => {
      console.log('\n✅ Chat terminé');
      resolve();
    });
    
    stream.on('error', (error) => {
      console.error('❌ Erreur:', error.message);
      reject(error);
    });
    
    const chatInterface = readline.createInterface({
      input: process.stdin,
      output: process.stdout,
      prompt: '💬 Vous: '
    });
    
    chatInterface.prompt();
    
    chatInterface.on('line', (message) => {
      if (message.toLowerCase() === 'exit') {
        stream.end();
        chatInterface.close();
        return;
      }
      stream.write({ name, language, message });
      chatInterface.prompt();
    });
  });
}

function askName() {
  return new Promise((resolve) => {
    rl.question('👤 Entrez votre nom: ', (name) => {
      resolve(name || 'Utilisateur');
    });
  });
}

function selectLanguage() {
  return new Promise((resolve) => {
    showLanguageMenu();
    rl.question('\nVotre choix (1-3): ', (choice) => {
      const languages = { '1': 'fr', '2': 'en', '3': 'ar' };
      const lang = languages[choice] || 'fr';
      console.log(`✅ Langue sélectionnée: ${lang}`);
      resolve(lang);
    });
  });
}

function changeServer() {
  return new Promise((resolve) => {
    console.log(`\n🔧 Serveur actuel: ${SERVER_HOST}`);
    rl.question('Nouveau serveur (IP:PORT): ', (server) => {
      if (server) {
        console.log(`✅ Nouveau serveur: ${server}`);
        console.log('⚠️  Redémarrez le client pour appliquer le changement');
      }
      resolve();
    });
  });
}

async function main() {
  console.log(`\n🔗 Connexion au serveur: ${SERVER_HOST}`);
  
  userName = await askName();
  currentLanguage = await selectLanguage();
  
  let running = true;
  
  while (running) {
    showMenu();
    
    const choice = await new Promise((resolve) => {
      rl.question('\nVotre choix: ', resolve);
    });
    
    try {
      switch (choice) {
        case '1':
          await sayHello(userName, currentLanguage);
          break;
        
        case '2':
          await sayHelloStream(userName, currentLanguage);
          break;
        
        case '3':
          await sayHelloChat(userName, currentLanguage);
          break;
        
        case '4':
          currentLanguage = await selectLanguage();
          break;
        
        case '5':
          await changeServer();
          break;
        
        case '0':
          console.log('\n👋 Au revoir!');
          running = false;
          break;
        
        default:
          console.log('❌ Choix invalide');
      }
    } catch (error) {
      console.error('❌ Une erreur est survenue:', error.message);
    }
    
    if (running) {
      await new Promise((resolve) => {
        rl.question('\nAppuyez sur Entrée pour continuer...', resolve);
      });
    }
  }
  
  rl.close();
  process.exit(0);
}

if (require.main === module) {
  main().catch(console.error);
}

module.exports = { sayHello, sayHelloStream, sayHelloChat };