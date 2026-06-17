import streamlit as st
from supabase import create_client, Client

# Configurações do Supabase (Suas chaves já integradas)
SUPABASE_URL = "https://ljglupchxveimwtzxvsw.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImxqZ2x1cGNoeHZlaW13dHp4dnN3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODE3MTEzNDMsImV4cCI6MjA5NzI4NzM0M30.WPIrmJmqbW7JQkCTzE-CK65S29x4KvnEG88D0q2rsM0"

# Inicializa o cliente do Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="Pesquisa GERTAXI", page_icon="🚖", layout="centered")

# Estilização corrigida para garantir contraste em qualquer tema
st.markdown("""
    <style>
    /* Força um fundo claro para o chat */
    .stApp { background-color: #f0f2f5; }
    
    /* Balão do Bot - Texto Escuro e Fundo Branco */
    .chat-bubble-bot { 
        background-color: #ffffff; 
        color: #111b21 !important; 
        padding: 12px; 
        border-radius: 10px; 
        margin-bottom: 10px; 
        box-shadow: 0px 1px 2px rgba(0,0,0,0.1); 
        max-width: 80%; 
    }
    
    /* Balão do Usuário - Texto Escuro e Fundo Verde Claro */
    .chat-bubble-user { 
        background-color: #d9fdd3; 
        color: #111b21 !important; 
        padding: 12px; 
        border-radius: 10px; 
        margin-bottom: 10px; 
        box-shadow: 0px 1px 2px rgba(0,0,0,0.1); 
        margin-left: auto; 
        max-width: 80%; 
        text-align: right; 
    }
    
    /* Força títulos e textos normais (como o nome) a ficarem escuros */
    h1, h2, h3, p, span, label { color: #202124 !important; }
    </style>
""", unsafe_allow_html=True)

# Título e Subtítulo - Agora protegidos pelo CSS acima
st.title("🚖 Pesquisa de Satisfação - GERTAXI")
st.write("Sua opinião é muito importante para nós!")
st.write("---")

# Lista de perguntas na ordem ideal do fluxo
PERGUNTAS = [
    {"campo": "nome", "texto": "Para começarmos, qual é o seu **Nome**?"},
    {"campo": "email", "texto": "Qual é o seu **E-mail** de contato?"},
    {"campo": "telefone", "texto": "E o seu **Telefone** com DDD?"},
    {"campo": "nota_atendimento_empresa", "texto": "Como você avalia o **atendimento geral da empresa**?\n\n*(Responda de 1 a 5, onde 1 é Muito Ruim e 5 é Excelente)*"},
    {"campo": "nota_agente_vendas", "texto": "Como você avalia o **atendimento do agente de vendas**?\n\n*(De 1 a 5)*"},
    {"campo": "nota_conforto_veiculo", "texto": "Em relação ao **conforto do veículo**, qual nota você daria?\n\n*(De 1 a 5)*"},
    {"campo": "nota_educacao_motorista", "texto": "Sobre a **educação e gentileza do motorista**, qual a sua nota?\n\n*(De 1 a 5)*"},
    {"campo": "nota_higiene_funcionarios", "texto": "Como avalia a **higiene dos funcionários**?\n\n*(De 1 a 5)*"},
    {"campo": "nota_pontualidade", "texto": "Em relação à **pontualidade dos funcionários**, qual nota você atribui?\n\n*(De 1 a 5)*"},
    {"campo": "nota_seguranca", "texto": "Como foi a sua sensação de **segurança durante a viagem**?\n\n*(De 1 a 5)*"},
    {"campo": "nota_geral", "texto": "De forma geral, como você avalia a **experiência completa do serviço**?\n\n*(De 1 a 5)*"},
    {"campo": "indicaria_empresa", "texto": "Você **indicaria a GERTAXI** para amigos ou familiares?\n\n*(Responda com Sim ou Não)*"},
    {"campo": "comentario", "texto": "Deixe aqui seu comentário final *(Crítica, Sugestão ou Elogio)*. Se não quiser deixar nenhum comentário, basta digitar 'Não'."}
]

# Inicializa as variáveis de estado do chat
if "passo" not in st.session_state:
    st.session_state.passo = 0
if "respostas" not in st.session_state:
    st.session_state.respostas = {}
if "historico" not in st.session_state:
    st.session_state.historico = []

# Exibe o histórico de conversas na tela
for msg in st.session_state.historico:
    if msg["autor"] == "bot":
        st.markdown(f'<div class="chat-bubble-bot">{msg["texto"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="chat-bubble-user">{msg["texto"]}</div>', unsafe_allow_html=True)

# Lógica do fluxo de perguntas
if st.session_state.passo < len(PERGUNTAS):
    pergunta_atual = PERGUNTAS[st.session_state.passo]
    
    # Exibe a pergunta atual do robô
    if not st.session_state.historico or st.session_state.historico[-1]["texto"] != pergunta_atual["texto"]:
        st.markdown(f'<div class="chat-bubble-bot">{pergunta_atual["texto"]}</div>', unsafe_allow_html=True)
    
    # Campo de entrada de texto para o usuário responder
    with st.form(key=f"form_passo_{st.session_state.passo}", clear_on_submit=True):
        resposta_usuario = st.text_input("Digite sua resposta aqui...", key=f"input_{st.session_state.passo}")
        enviou = st.form_submit_button("Enviar ➔")
        
        if enviou and resposta_usuario.strip() != "":
            campo = pergunta_atual["campo"]
            
            # Validação simples para campos de nota
            if "nota" in campo:
                try:
                    nota = int(resposta_usuario)
                    if 1 <= nota <= 5:
                        st.session_state.respostas[campo] = nota
                    else:
                        st.warning("Por favor, digite uma nota válida entre 1 e 5.")
                        st.stop()
                except ValueError:
                    st.warning("Por favor, digite apenas o número da nota (ex: 5).")
                    st.stop()
            else:
                st.session_state.respostas[campo] = resposta_usuario
            
            # Atualiza histórico visual
            st.session_state.historico.append({"autor": "bot", "texto": pergunta_atual["texto"]})
            st.session_state.historico.append({"autor": "user", "texto": resposta_usuario})
            
            # Avança para o próximo passo
            st.session_state.passo += 1
            st.rerun()

else:
    # Fim do questionário: Salva tudo no Supabase
    if "salvou" not in st.session_state:
        try:
            supabase.table("pesquisa_satisfacao").insert(st.session_state.respostas).execute()
            st.session_state.salvou = True
        except Exception as e:
            st.error(f"Erro ao salvar os dados: {e}")
            
    st.markdown('<div class="chat-bubble-bot">Muito obrigado! Suas respostas foram registradas com sucesso. A GERTAXI agradece a sua preferência! 🚖✨</div>', unsafe_allow_html=True)