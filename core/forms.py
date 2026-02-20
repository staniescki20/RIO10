from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Perfil, Atleta, Treinador, Clube, HistoricoAtleta, Treino, Jogo
from django.forms.widgets import CheckboxSelectMultiple
from django.forms.utils import flatatt
from django.utils.html import format_html
from django.contrib.auth.forms import SetPasswordForm

class BootstrapCheckboxSelectMultiple(CheckboxSelectMultiple):
    def render_option(self, selected_choices, option_value, option_label, attrs):
        option_value = str(option_value)
        final_attrs = self.build_attrs(attrs, type='checkbox', name=self.name)

        if option_value in selected_choices:
            final_attrs['checked'] = 'checked'

        label_for = final_attrs.get('id', None) or self.id_for_label(option_value)

        option_html = format_html(
            '<div class="form-check form-check-inline">'
            '<input type="checkbox" class="form-check-input" value="{0}" name="{1}" id="{2}"{3} />'
            '<label class="form-check-label" for="{2}">{4}</label></div>',
            option_value,
            self.name,
            label_for,
            flatatt(final_attrs),
            option_label
        )

        return option_html

class CadastroForm(UserCreationForm):
    first_name = forms.CharField(max_length=254, required=True, help_text='Required.')
    email = forms.EmailField(max_length=254, required=True, help_text='Required. Enter a valid email address.')
    tipo_cadastro = forms.ChoiceField(choices=[('atleta', 'Atleta'), ('treinador', 'Treinador'), ('clube', 'Clube')])  
    foto_perfil = forms.ImageField(required=False, widget=forms.ClearableFileInput(attrs={'class': 'form-control-file'}))

    class Meta:
        model = User
        fields = ['first_name','email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super(CadastroForm, self).__init__(*args, **kwargs)

        for field_name in self.fields:
            field = self.fields[field_name]
            field.widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']  
        user.save()

        perfil = Perfil.objects.create(user=user, tipo_cadastro=self.cleaned_data['tipo_cadastro'])

        return user
    
class CustomAuthenticationForm(AuthenticationForm):
    class Meta:
        model = User
        fields = ['username', 'password']

    def __init__(self, *args, **kwargs):
        super(CustomAuthenticationForm, self).__init__(*args, **kwargs)

        for field_name in self.fields:
            field = self.fields[field_name]
            field.widget.attrs.update({'class': 'form-control'})

class CustomSetPasswordForm(SetPasswordForm):
    class Meta:
        model = User 
        fields = ['new_password1', 'new_password2']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['new_password1'].label = 'Nova Senha'
        self.fields['new_password2'].label = 'Confirme a Nova Senha'

        for field_name in ['new_password1', 'new_password2']:
            field = self.fields[field_name]
            field.widget.attrs.update({'class': 'form-control'})
 
class ComplementoAtletaForm(forms.ModelForm):
    POSICAO_CHOICES = [('atacante', 'Atacante'), ('meio_campo', 'Meio-Campo'), ('defensor', 'Defensor'), ('goleiro', 'Goleiro'), ('volante', 'Volante'), ('zagueiro', 'Zagueiro'), ('meia', 'Meia'), ('meia_atacante', 'Meia-Atacante'), ('centroavante', 'Centroavante'), ('ponta_esquerda', 'Ponta-Esquerda'), ('ponta_direita', 'Ponta-Direita'), ('meia_esquerda', 'Meia-Esquerda'), ('meia_direita', 'Meia-Direita'), ('segundo_volante', 'Segundo-Volante'), ('segundo_atacante', 'Segundo-Atacante'), ('lateral_direito', 'Lateral-Direito'), ('lateral_esquerdo', 'Lateral-Esquerdo'),]
    PE_BOM_CHOICES = [('esquerdo', 'Esquerdo'),('direito', 'Direito'), ('ambidestro', 'Ambidestro'),]
    CARACTERISTICA_CHOICES = [('rapido', 'Rápido'), ('driblador', 'Driblador'), ('bom_passe', 'Bom Passe'), ('bom_chute', 'Bom Chute'), ('bom_jogo_aereo', 'Bom Jogo Aéreo'), ('tatico', 'Tático'), ('forte', 'Forte'), ('resistente', 'Resistente'),('agil', 'Ágil'), ('habilidoso', 'Habilidoso'), ('defensivo', 'Defensivo'), ('marcador', 'Marcador'), ('inteligente', 'Inteligente'), ('disciplinado', 'Disciplinado'), ('lider', 'Líder'), ('resiliente', 'Resiliente'), ('colaborativo', 'Colaborativo'), ('adaptavel', 'Adaptável'),]

    data_nascimento = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    nacionalidade = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}), required=False)
    segunda_nacionalidade = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}), required=False)
    agente = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}), required=False)
    altura = forms.DecimalField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    peso = forms.DecimalField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    telefone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}), required=False)
    clube_atual = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Sem Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    posicao = forms.ChoiceField(choices=POSICAO_CHOICES, label='Posição', widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    pe_bom = forms.ChoiceField(choices=PE_BOM_CHOICES, label='Pe Bom', widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    caracteristica = forms.MultipleChoiceField(choices=CARACTERISTICA_CHOICES, label='Características', widget=BootstrapCheckboxSelectMultiple(), required=False)

    # Campos para o histórico
    historico1_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico1_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico1_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico1_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico1_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico1_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 2
    historico2_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico2_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico2_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico2_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico2_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico2_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 3
    historico3_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico3_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico3_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico3_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico3_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico3_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 4
    historico4_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico4_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico4_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico4_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico4_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico4_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 5
    historico5_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico5_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico5_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico5_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico5_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico5_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 6
    historico6_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico6_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico6_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico6_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico6_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico6_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 7
    historico7_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico7_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico7_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico7_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico7_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico7_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 8
    historico8_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico8_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico8_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico8_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico8_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico8_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 9
    historico9_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico9_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico9_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico9_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico9_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico9_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    # Campos do histórico 10
    historico10_data_inicio = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico10_data_fim = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    historico10_clube = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Escolha um Clube", widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    historico10_partidas = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico10_gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)
    historico10_assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}), required=False)

    class Meta:
        model = Atleta
        fields = ['posicao', 'nacionalidade', 'segunda_nacionalidade', 'agente', 'altura', 'peso', 'data_nascimento', 'pe_bom', 'caracteristica', 'telefone', 'clube_atual', 'historico1_data_inicio', 'historico1_data_fim', 'historico1_clube', 'historico1_partidas', 'historico1_gols', 'historico1_assistencias', 'historico2_data_inicio', 'historico2_data_fim', 'historico2_clube', 'historico2_partidas', 'historico2_gols', 'historico2_assistencias', 'historico3_data_inicio', 'historico3_data_fim', 'historico3_clube', 'historico3_partidas', 'historico3_gols', 'historico3_assistencias', 'historico4_data_inicio', 'historico4_data_fim', 'historico4_clube', 'historico4_partidas', 'historico4_gols', 'historico4_assistencias', 'historico5_data_inicio', 'historico5_data_fim', 'historico5_clube', 'historico5_partidas', 'historico5_gols', 'historico5_assistencias', 'historico6_data_inicio', 'historico6_data_fim', 'historico6_clube', 'historico6_partidas', 'historico6_gols', 'historico6_assistencias', 'historico7_data_inicio', 'historico7_data_fim', 'historico7_clube', 'historico7_partidas', 'historico7_gols', 'historico7_assistencias', 'historico8_data_inicio', 'historico8_data_fim', 'historico8_clube', 'historico8_partidas', 'historico8_gols', 'historico8_assistencias', 'historico9_data_inicio', 'historico9_data_fim', 'historico9_clube', 'historico9_partidas', 'historico9_gols', 'historico9_assistencias', 'historico10_data_inicio', 'historico10_data_fim', 'historico10_clube', 'historico10_partidas', 'historico10_gols', 'historico10_assistencias']

    def save(self, user):
        atleta = super(ComplementoAtletaForm, self).save(commit=False)
        atleta.perfil = Perfil.objects.get(user=user)
        atleta.save()

        for i in range(1, 12):
            historico_data_inicio = self.cleaned_data.get(f'historico{i}_data_inicio')
            historico_data_fim = self.cleaned_data.get(f'historico{i}_data_fim')
            clube = self.cleaned_data.get(f'historico{i}_clube')
            partidas = self.cleaned_data.get(f'historico{i}_partidas')
            gols = self.cleaned_data.get(f'historico{i}_gols')
            assistencias = self.cleaned_data.get(f'historico{i}_assistencias')

            if all([historico_data_inicio, historico_data_fim, clube, partidas, gols, assistencias]):
                HistoricoAtleta.objects.create(
                    atleta=atleta,
                    data_inicio=historico_data_inicio,
                    data_fim=historico_data_fim,
                    clube=clube,
                    partidas=partidas,
                    gols=gols,
                    assistencias=assistencias
                )
                
    def save_historico(self, atleta):
        for i in range(1, 12):  # Ajustei para iterar de 1 a 10
            historico_data_inicio = self.cleaned_data.get(f'historico{i}_data_inicio')
            historico_data_fim = self.cleaned_data.get(f'historico{i}_data_fim')
            clube = self.cleaned_data.get(f'historico{i}_clube')
            partidas = self.cleaned_data.get(f'historico{i}_partidas')
            gols = self.cleaned_data.get(f'historico{i}_gols')
            assistencias = self.cleaned_data.get(f'historico{i}_assistencias')

            if all([historico_data_inicio, historico_data_fim, clube, partidas, gols, assistencias]):
                HistoricoAtleta.objects.create(
                    atleta=atleta,
                    data_inicio=historico_data_inicio,
                    data_fim=historico_data_fim,
                    clube=clube,
                    partidas=partidas,
                    gols=gols,
                    assistencias=assistencias
                )            


        return atleta

class ComplementoTreinadorForm(forms.ModelForm):
    ESQUEMA_CHOICES = [('4-4-2','4-4-2'),('4-3-3','4-3-3'),('4-2-3-1','4-2-3-1'),('4-1-4-1','4-1-4-1'),('3-5-2','3-5-2'),('3-4-3','3-4-3'),('3-4-1-2','3-4-1-2'),('3-6-1','3-6-1'),('5-4-1','5-4-1'),('5-3-2','5-3-2'),('5-2-3','5-2-3')]
    FORMA_CHOICES = [('ofensivo', 'Ofensivo'), ('defensivo', 'Defensivo'), ('equilibrado', 'Equilibrado'), ('Posse de Bola','Posse de Bola'), ('Contra-ataque', 'Contra-ataque'), ('Pressão', 'Pressão'), ('Direto', 'Direto'), ('Posição', 'Posição'), ('Tiki-Taka','Tiki-Taka'), ('Aéreo', 'Aéreo'), ('Transição', 'Transição'), ('Controle', 'Controle'), ('Pressão', 'Pressão'), ('Posse-de-bola', 'Posse-de-bola'), ('Marcação', 'Marcação')]


    data_nascimento = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), required=False)
    esquema_preferido = forms.ChoiceField(choices=ESQUEMA_CHOICES, label='esquema_preferido', widget=forms.Select(attrs={'class': 'form-control'}))
    forma_jogo_preferido = forms.ChoiceField(choices=FORMA_CHOICES, label='forma_jogo_preferido', widget=forms.Select(attrs={'class': 'form-control'}))
    nacionalidade = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    segunda_nacionalidade = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    agente = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    #curriculo = forms.FileField(label='curriculo', widget=forms.FileInput(attrs={'class': 'form-control'}))
    telefone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))
    clube_atual = forms.ModelChoiceField(queryset=Clube.objects.all(), empty_label="Sem Clube", widget=forms.Select(attrs={'class': 'form-control'}),required=False)

    class Meta:
        model = Treinador
        fields = ['data_nascimento','esquema_preferido', 'forma_jogo_preferido', 'nacionalidade', 'segunda_nacionalidade', 'agente', 'telefone', 'clube_atual']

    def clean_curriculo(self):
            curriculo = self.cleaned_data['curriculo']
            # Verifica se o arquivo é do tipo PDF ou DOCX
            if not curriculo.name.endswith('.pdf') and not curriculo.name.endswith('.docx'):
                raise forms.ValidationError("Por favor, envie um arquivo PDF ou DOCX válido.")
            # Verifica se o tamanho do arquivo é menor que 20MB
            if curriculo.size > 20 * 1024 * 1024:
                raise forms.ValidationError("O tamanho máximo permitido para o arquivo é de 20MB.")
            return curriculo

    def save(self, user):
        treinador = super(ComplementoTreinadorForm, self).save(commit=False)
        treinador.perfil = Perfil.objects.get(user=user)
        treinador.save()
        return treinador

class ComplementoClubeForm(forms.ModelForm):

    Divisao_choices = [('primeira_divisão', 'Primeira Divisão'), ('segunda_divisão','Segunda Divisão'), ('terceira_divisão','Terceira Divisão'), ('quarta_divisão', 'Quarta Divisão'), ('sem_divisao', 'Sem Divisão')]

    regiao = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    cidade = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    pais = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    telefone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))
    campeonato_que_disputa = forms.ChoiceField(choices=Divisao_choices, label='Campeonato que Disputa', widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = Clube
        fields = ['regiao', 'cidade', 'pais', 'telefone', 'campeonato_que_disputa']

    def save(self, user):
        clube = super(ComplementoClubeForm, self).save(commit=False)
        clube.perfil = Perfil.objects.get(user=user)
        clube.save()
        return clube
    
class TreinoAtletaForm(forms.ModelForm):

    fundamento_choice = [('drible', 'Drible'), ('passe', 'Passe'), ('chute', 'Chute'), ('cabeceio', 'Cabeceio'), ('controle_bola', 'Controle de bola'), ('marcacao', 'Marcação'), ('posicionamento_tatico', 'Posicionamento tático'), ('condicionamento', 'Condicionamento físico'), ('jogada_ensaiada', 'Jogada Ensaida'), ('bola_parada', 'Bola Parada')]

    data = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    tempo = forms.DurationField(widget=forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}))
    fundamento = forms.ChoiceField(choices=fundamento_choice, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = Treino
        fields = ['data', 'tempo', 'fundamento']

    def save(self, atleta):
        treino = super(TreinoAtletaForm, self).save(commit=False)
        treino.atleta = atleta
        treino.save()
        return treino

class JogoAtletaForm(forms.ModelForm):
    data = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    partida = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    minutagem = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control', 'max_value': 90, 'min_value': 0}))
    gols = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}))
    assistencias = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control'}))
    cartao_amarelo = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control', 'max_value': 2}))
    cartao_vermelho = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control', 'max_value': 1}))

    class Meta:
        model = Jogo
        fields = ['data', 'partida', 'minutagem', 'gols', 'assistencias', 'cartao_amarelo', 'cartao_vermelho']

    def save(self, atleta):
        jogo = super(JogoAtletaForm, self).save(commit=False)
        jogo.atleta = atleta
        jogo.save()
        return jogo
    
class EdicaoCadastroForm(forms.Form):
    campo_a_ser_editado = forms.CharField(max_length=350, widget=forms.TextInput(attrs={'class': 'form-control'}))
