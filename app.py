import streamlit as st
from supabase import create_client, Client

# Configurações do Supabase
SUPABASE_URL = "https://ljglupchxveimwtzxvsw.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImxqZ2x1cGNoeHZlaW13dHp4dnN3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODE3MTEzNDMsImV4cCI6MjA5NzI4NzM0M30.WPIrmJmqbW7JQkCTzE-CK65S29x4KvnEG88D0q2rsM0"

# Inicializa o cliente do Supabase
if "supabase_client" not in st.session_state:
    st.session_state.supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
supabase = st.session_state.supabase_client

st.set_page_config(page_title="Pesquisa GERTAXI", page_icon="🚖", layout="centered")

# Estilo visual dos balões de conversa (respeitando o tema claro/escuro)
st.markdown("""
    <style>
    .chat-bubble-bot { 
        padding: 12px; 
        border-radius: 10px; 
        margin-bottom: 10px; 
        border: 1px solid rgba(128, 128, 128, 0.2);
        max-width: 80%; 
    }
    .chat-bubble-user { 
        padding: 12px; 
        border-radius: 10px; 
        margin-bottom: 10px; 
        border: 1px solid rgba(128, 128, 128, 0.2);
        margin-left: auto; 
        max-width: 80%; 
        text-align: right; 
    }
    </style>
""", unsafe_allow_html=True)

st.title("🚖 Pesquisa de Satisfação - GERTAXI")
st.write("Sua opinião é muito importante para nós!")
st.write("---")

# Definição das perguntas com seus respectivos tipos de entrada
PERGUNTAS = [
    {"campo": "nome", "tipo": "texto", "texto": "Para começarmos, qual é o seu **Nome**?"},
    {"campo": "email", "tipo": "texto", "texto": "Qual é o seu **E-mail** de contato?"},
    {"campo": "telefone", "tipo": "texto", "texto": "E o seu **Telefone** com DDD?"},
    {"campo": "nota_atendimento_empresa", "tipo": "nota", "texto": "Como você avalia o **atendimento geral da empresa**?\n\n*(1 = Muito Ruim, 5 = Excelente)*"},
    {"campo": "nota_agente_vendas", "tipo": "nota", "texto": "Como você avalia o **atendimento do agente de vendas**?"},
    {"campo": "nota_conforto_veiculo", "tipo": "nota", "texto": "Informa a nota para o **conforto do veículo**:"},
    {"campo": "nota_educacao_motorista", "tipo": "nota", "texto": "Sobre a **educação e gentileza do motorista**, qual a sua nota?"},
    {"campo": "nota_higiene_funcionarios", "tipo": "nota", "texto": "Como avalia a **higiene dos funcionários**?"},
    {"campo": "nota_pontualidade", "tipo": "nota", "texto": "Em relação à **pontualidade**, qual nota você atribui?"},
    {"campo": "nota_seguranca", "tipo": "nota", "texto": "Como foi a sua sensação de **segurança durante a viagem**?"},
    {"campo": "nota_geral", "tipo": "nota", "texto": "De forma geral, como você avalia a **experiência completa do serviço**?"},
    {"campo": "indicaria_empresa", "tipo": "selecao", "opcoes": ["Sim", "Não"], "texto": "Você **indicaria a GERTAXI** para amigos ou familiares?"},
    {"campo": "comentario", "tipo": "texto", "texto": "Deixe seu comentário final *(Crítica, Sugestão ou Elogio)*. Se não quiser, pode digitar 'Não'."}
]

# Inicializa variáveis de estado
if "passo" not in st.session_state:
    st.session_state.passo = 0
if "respostas" not in st.session_state:
    st.session_state.respostas = {}
if "historico" not in st.session_state:
    st.session_state.historico = []

# Exibe o histórico de conversas
for msg in st.session_state.historico:
    classe = "chat-bubble-bot" if msg["autor"] == "bot" else "chat-bubble-user"
    st.markdown(f'<div class="{classe}">{msg["texto"]}</div>', unsafe_allow_html=True)

# Lógica do fluxo de perguntas
if st.session_state.passo < len(PERGUNTAS):
    pergunta_atual = PERGUNTAS[st.session_state.passo]
    
    # Exibe a pergunta do bot
    if not st.session_state.historico or st.session_state.historico[-1]["texto"] != pergunta_atual["texto"]:
        st.markdown(f'<div class="chat-bubble-bot">{pergunta_atual["texto"]}</div>', unsafe_allow_html=True)
    
    # Cria o formulário dinâmico baseado no tipo da pergunta
    with st.form(key=f"form_passo_{st.session_state.passo}", clear_on_submit=True):
        
        # Altera o tipo de input dependendo da pergunta
        if pergunta_atual["tipo"] == "nota":
            # Lista suspensa para notas de 1 a 5
            resposta_usuario = st.selectbox("Escolha uma nota:", options=[5, 4, 3, 2, 1], key=f"input_{st.session_state.passo}")
        elif pergunta_atual["tipo"] == "selecao":
            # Lista suspensa para Sim / Não
            resposta_usuario = st.selectbox("Selecione uma opção:", options=pergunta_atual["opcoes"], key=f"input_{st.session_state.passo}")
        else:
            # Campo digitável normal para textos/dados
            resposta_usuario = st.text_input("Digite sua resposta aqui...", key=f"input_{st.session_state.passo}")
            
        enviou = st.form_submit_button("Enviar ➔")
        
        if enviou:
            # Se for campo de texto vazio, impede o envio
            if pergunta_atual["tipo"] == "texto" and resposta_usuario.strip() == "":
                st.warning("Por favor, preencha o campo antes de enviar.")
                st.stop()
                
            campo = pergunta_atual["campo"]
            st.session_state.respostas[campo] = resposta_usuario
            
            # Atualiza o histórico visual da conversa
            st.session_state.historico.append({"autor": "bot", "texto": pergunta_atual["texto"]})
            st.session_state.historico.append({"autor": "user", "texto": str(resposta_usuario)})
            
            # Avança o fluxo e recarrega a página
            st.session_state.passo += 1
            st.rerun()

else:
    # Fim do questionário: grava no Supabase
    if "salvou" not in st.session_state:
        try:
            supabase.table("pesquisa_satisfacao").insert(st.session_state.respostas).execute()
            st.session_state.salvou = True
        except Exception as e:
            st.error(f"Erro ao salvar os dados: {e}")
            
    st.markdown('<div class="chat-bubble-bot">Muito obrigado! Suas respostas foram registradas com sucesso. A GERTAXI agradece a sua preferência! 🚖✨</div>', unsafe_allow_html=True)