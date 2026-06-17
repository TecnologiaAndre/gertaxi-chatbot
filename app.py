import streamlit as st
from supabase import create_client, Client
import re

# Configurações do Supabase usando Secrets (SEGURO)
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

# Inicializa o cliente do Supabase
if "supabase_client" not in st.session_state:
    st.session_state.supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
supabase = st.session_state.supabase_client

st.set_page_config(page_title="Pesquisa GERTAXI", page_icon="🚖", layout="centered")

# --- FORÇAR TEMA ESCURO PREDILETO VIA CSS ---
st.markdown("""
    <style>
    /* Força o fundo geral da página para o grafite escuro */
    .stApp, [data-testid="stAppViewContainer"] { 
        background-color: #1a1c1e !important; 
    }
    
    /* Garante que todos os textos nativos do Streamlit fiquem brancos */
    h1, h2, h3, p, span, label, .stMarkdown { 
        color: #ffffff !important; 
    }
    
    /* Balão do Bot (GERTAXI) - Cinza escuro com borda sutil e destaques em amarelo */
    .chat-bubble-bot { 
        background-color: #2d3034;
        color: #ffffff !important;
        padding: 14px; 
        border-radius: 12px 12px 12px 2px; 
        margin-bottom: 12px; 
        border: 1px solid rgba(255, 255, 255, 0.1);
        max-width: 85%; 
        font-family: sans-serif;
    }
    .chat-bubble-bot strong { 
        color: #ffcc00 !important; 
    }
    
    /* Balão do Usuário - Amarelo GERTAXI (Texto escuro para leitura perfeita) */
    .chat-bubble-user { 
        background-color: #ffcc00;
        color: #111111 !important;
        padding: 14px; 
        border-radius: 12px 12px 2px 12px; 
        margin-bottom: 12px; 
        margin-left: auto; 
        max-width: 85%; 
        text-align: right;
        font-family: sans-serif;
        font-weight: 500;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
    }
    .chat-bubble-user * { 
        color: #111111 !important; 
    }
    
    /* Ajuste visual para os inputs e caixas de seleção no tema escuro */
    div[data-baseweb="select"], input {
        background-color: #2d3034 !important;
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🚖 Pesquisa de Satisfação - GERTAXI")
st.write("Sua opinião nos ajuda a evoluir sempre!")
st.write("---")

# Definição das perguntas com seus respectivos tipos de entrada
PERGUNTAS = [
    {"campo": "nome", "tipo": "texto", "texto": "Para começarmos, qual é o seu **Nome**?"},
    {"campo": "email", "tipo": "texto", "texto": "Qual é o seu **E-mail** de contato?"},
    {"campo": "telefone", "tipo": "texto", "texto": "E o seu **Telefone** com DDD? *(Apenas números)*"},
    {"campo": "nota_atendimento_empresa", "tipo": "nota", "texto": "Como você avalia o **atendimento geral da empresa**?\n\n*(5 = Excelente, 1 = Muito Ruim)*"},
    {"campo": "nota_agente_vendas", "tipo": "nota", "texto": "Como você avalia o **atendimento do agente de vendas**?"},
    {"campo": "nota_conforto_veiculo", "tipo": "nota", "texto": "Sua nota para o **conforto do veículo**:"},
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
    
    # Formulário de entrada
    with st.form(key=f"form_passo_{st.session_state.passo}", clear_on_submit=True):
        
        if pergunta_atual["tipo"] == "nota":
            resposta_usuario = st.selectbox("Escolha uma nota:", options=[5, 4, 3, 2, 1], key=f"input_{st.session_state.passo}")
        elif pergunta_atual["tipo"] == "selecao":
            resposta_usuario = st.selectbox("Selecione uma opção:", options=pergunta_atual["opcoes"], key=f"input_{st.session_state.passo}")
        else:
            resposta_usuario = st.text_input("Digite sua resposta aqui...", key=f"input_{st.session_state.passo}")
            
        enviou = st.form_submit_button("Enviar ➔")
        
        if enviou:
            campo_atual = pergunta_atual["campo"]
            
            # --- VALIDAÇÕES CORRIGIDAS ---
            if pergunta_atual["tipo"] == "texto":
                texto_limpo = str(resposta_usuario).strip()
                if texto_limpo == "":
                    st.warning("O campo não pode ficar vazio.")
                    st.stop()
                
                if campo_atual == "nome":
                    if any(char.isdigit() for char in texto_limpo):
                        st.error("Por favor, digite um nome válido sem números.")
                        st.stop()
                        
                elif campo_atual == "email":
                    padrao_email = r"^[\w\.-]+@[\w\.-]+\.\w+$"
                    if not re.match(padrao_email, texto_limpo):
                        st.error("Por favor, insira um formato de e-mail válido (exemplo@dominio.com).")
                        st.stop()
                        
                elif campo_atual == "telefone":
                    apenas_numeros = re.sub(r"\D", "", texto_limpo)
                    if len(apenas_numeros) < 10:
                        st.error("Por favor, insira um telefone válido com DDD (ex: 85999998888).")
                        st.stop()
                    resposta_usuario = apenas_numeros
            
            # Salva o dado coletado no estado da sessão
            st.session_state.respostas[campo_atual] = resposta_usuario
            
            # Garante que o histórico salve o valor em formato de texto para exibição visual
            st.session_state.historico.append({"autor": "bot", "texto": pergunta_atual["texto"]})
            st.session_state.historico.append({"autor": "user", "texto": str(resposta_usuario)})
            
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
            
    st.markdown('<div class="chat-bubble-bot">Muito obrigado! Suas respostas foram registradas com sucesso. A GERTAXI agradece a sua preferência e confiança! 🚖✨</div>', unsafe_allow_html=True)
    
    st.write("---")
    st.link_button("Conheça mais serviços no nosso site oficial ➔", "https://www.vadegertaxi.com.br")