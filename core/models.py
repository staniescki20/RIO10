
# models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


def user_directory_path(instance, filename):
    return f'user_{instance.user.id}/{filename}'

class ResetToken(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=255)
    created_at = models.DateTimeField(default=timezone.now)

    def is_valid(self):
        # Define o tempo de validade do token (1 hora neste exemplo)
        expiration_time = timezone.timedelta(hours=1)
        return timezone.now() - self.created_at < expiration_time

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    tipo_cadastro = models.CharField(max_length=20, choices=[('atleta', 'Atleta')])  
    foto_perfil = models.ImageField(upload_to=user_directory_path, null=True, blank=True)
    
    def __str__(self):
        return self.user.username

class Atleta(models.Model):
    perfil = models.OneToOneField(Perfil, on_delete=models.CASCADE, related_name='atleta_profile')
    posicao = models.CharField(max_length=50)
    data_nascimento = models.DateField()
    nacionalidade = models.CharField(max_length=50, default='Brasileiro (a)')
    segunda_nacionalidade = models.CharField(max_length=50, default='Não Possui')
    agente = models.CharField(max_length=50, default='Não Possui')
    altura = models.DecimalField(max_digits=5, decimal_places=2)
    peso = models.DecimalField(max_digits=5, decimal_places=2)
    pe_bom = models.CharField(max_length=20)
    caracteristica = models.TextField()
    telefone = models.CharField(max_length=20)
    clube_atual = models.CharField(max_length=50, blank=True, null=True)
    
class Treinador(models.Model):
    perfil = models.OneToOneField(Perfil, on_delete=models.CASCADE, related_name='treinador_profile')
    data_nascimento = models.DateField(default=timezone.now)
    esquema_preferido = models.CharField(max_length=50)    
    forma_jogo_preferido = models.CharField(max_length=50)
    nacionalidade = models.CharField(max_length=50, default='Brasileiro (a)')
    segunda_nacionalidade = models.CharField(max_length=50, default='Não Possui')
    agente = models.CharField(max_length=50, default='Não Possui')
    curriculo = models.FileField(upload_to='static/curriculos/', null=True, blank=True)
    telefone = models.CharField(max_length=20)
    clube_atual = models.CharField(max_length=50, null=True, blank=True)

class Clube(models.Model):
    perfil = models.OneToOneField(Perfil, on_delete=models.CASCADE, related_name='clube_profile')
    regiao = models.CharField(max_length=50)
    cidade = models.CharField(max_length=50)
    pais = models.CharField(max_length=50, default='Brasil')
    telefone = models.CharField(max_length=20)
    campeonato_que_disputa = models.CharField(max_length=50)


    @classmethod
    def get_sem_clube(cls):
        sem_clube, _ = cls.objects.get_or_create(regiao="Sem Clube", cidade="Sem Clube", telefone="", campeonato_que_disputa="")
        return sem_clube
    
    def __str__(self):
        return self.perfil.user.first_name

class HistoricoAtleta(models.Model):
    atleta = models.ForeignKey(Atleta, on_delete=models.CASCADE, related_name='historicos')
    data_inicio = models.DateField()
    data_fim = models.DateField()
    clube = models.ForeignKey(Clube, on_delete=models.CASCADE)
    partidas = models.IntegerField()
    gols = models.IntegerField()
    assistencias = models.IntegerField()

class Treino(models.Model):
    atleta = models.ForeignKey(Atleta, on_delete=models.CASCADE, related_name='treino')
    data = models.DateField()
    tempo = models.DurationField()
    fundamento = models.CharField(max_length=50)

class Jogo(models.Model):
    atleta = models.ForeignKey(Atleta, on_delete=models.CASCADE, related_name='jogo')
    data = models.DateField()
    partida = models.CharField(max_length=50)
    minutagem = models.IntegerField()
    gols = models.IntegerField()
    assistencias = models.IntegerField()
    cartao_amarelo = models.IntegerField()
    cartao_vermelho = models.IntegerField()


class DadosReais_Jogo(models.Model):
    atleta = models.ForeignKey(Atleta, on_delete=models.CASCADE, related_name='dadosreais_jogo')
    Total_minutagem = models.IntegerField()
    Total_partidas = models.IntegerField()
    Total_gols = models.IntegerField()
    Total_assistencias = models.IntegerField()
    Total_cartao_amarelo = models.IntegerField()
    Total_cartao_vermelho = models.IntegerField()
    

class SolicitacaoEdicaoCadastro(models.Model):
    perfil = models.ForeignKey(User, on_delete=models.CASCADE)
    campo_a_ser_editado = models.CharField(max_length=350)
    data = models.DateTimeField(default=timezone.now)