
class Main_patterns:

    def __init__(self, Samples):
        self.seq1_channels = 24
        self.seq2_channels = 4
        self.total_synths = 2
        
        self.largo = len(Samples.wav_files) # Cantidad de samples totales
        self.mtx_p = [[[0] * 16 for _ in range(self.seq1_channels)] for _ in range(32)]  # Matrix de 32 patterns del sequenciador 1
        self.mtx_p_2 = [[[0] * 16 for _ in range(self.seq2_channels)] for _ in range(32)]  # Matrix de 32 patterns del sequenciador 2
        self.mtx_synth = [[[0] * 16 for _ in range(self.total_synths)] for _ in range(32)]  # Matrix de 32 patterns para el SYNTH 1 y 2