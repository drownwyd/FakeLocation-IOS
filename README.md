# iPhone Location Spoofer (iOS 17+ Support)

Uma ferramenta gráfica em Python para alterar a localização GPS do seu iPhone/iPad. Este projeto foi desenvolvido para suportar versões modernas do iOS (incluindo iOS 17 e superior) utilizando o Developer Disk Image (DDI) e tunelamento seguro (RSD).

## 🚀 Funcionalidades

*   **Interface Gráfica Simples (GUI):** Fácil de usar sem necessidade de comandos complexos.
*   **Suporte a iOS 17+:** Utiliza `tunneld` e conexão RSD para contornar as novas proteções de segurança da Apple.
*   **Modo Persistente:** Mantém a localização simulada ativa mesmo após o envio do comando.
*   **Verificações Automáticas:** Detecta Modo Desenvolvedor, monta imagens de desenvolvedor (DDI) e inicia serviços de tunelamento automaticamente.
*   **Logs Detalhados:** Área de log integrada para facilitar o diagnóstico de problemas.

## 📋 Pré-requisitos

Antes de começar, certifique-se de ter o seguinte instalado:

1.  **Python 3.8+**: [Baixar Python](https://www.python.org/downloads/) (Certifique-se de marcar "Add Python to PATH" na instalação).
2.  **iTunes (ou Apple Devices):** Necessário para instalar os drivers USB da Apple no Windows.
    *   Se instalou pela Microsoft Store, deve funcionar. Se tiver problemas, tente a versão "desktop" do site da Apple.
3.  **Visual C++ Build Tools:** Algumas dependências Python podem solicitar isso durante a instalação.

## 🛠️ Instalação

1.  Clone este repositório ou baixe o código.
2.  Abra um terminal na pasta do projeto.
3.  Instale as dependências:

```bash
pip install -r requirements.txt
```

## 📱 Preparando o iPhone

1.  Conecte o iPhone ao computador via USB.
2.  Desbloqueie a tela e toque em **"Confiar"** no alerta "Confiar neste Computador?".
3.  **Ative o Modo Desenvolvedor:**
    *   Vá em `Ajustes` -> `Privacidade e Segurança` -> `Modo Desenvolvedor`.
    *   Ative a chave e reinicie o aparelho se solicitado.

## ▶️ Como Usar

> **IMPORTANTE (Windows):** Para que o serviço de tunelamento funcione corretamente no iOS 17+, é recomendável executar o script como **Administrador**.

1.  Clique com o botão direito no Terminal (PowerShell ou CMD) e escolha **"Executar como Administrador"**.
2.  Navegue até a pasta do projeto.
3.  Execute o script:

```bash
python location_spoofer.py
```

4.  Na janela do programa:
    *   Clique em **"Conectar Dispositivo"**.
    *   Aguarde a verificação da DDI (pode levar alguns segundos na primeira vez).
    *   Insira a Latitude e Longitude desejadas.
    *   Clique em **"Definir Localização"**.

Se tudo der certo, o log mostrará "Localização enviada via DVT (iOS 17+) com Sucesso!".

## ❓ Solução de Problemas Comuns

*   **Erro "DeveloperModeIsNotEnabled":**
    *   Certifique-se de ter ativado o modo nas configurações do iPhone.
    *   Tente reiniciar o aparelho.

*   **Erro "Unable to connect to Tunneld" ou Falha de Conexão no iOS 17:**
    *   Certifique-se de estar rodando o script como **Administrador**.
    *   Verifique se nenhum firewall está bloqueando o Python.

*   **A localização volta para a real depois de alguns segundos:**
    *   O programa foi atualizado para manter a conexão ativa. **Não feche** a janela do "Location Spoofer" enquanto quiser manter a localização falsa.

## ⚠️ Aviso Legal

Esta ferramenta é destinada apenas para fins educacionais, de pesquisa e testes de desenvolvimento. O uso para trapacear em jogos ou violar termos de serviço de aplicativos é de responsabilidade exclusiva do usuário.

## 📄 Licença

Este projeto é open-source. Sinta-se livre para modificar e distribuir.
