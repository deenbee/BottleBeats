import time
import threading
import queue
import numpy as np
import sys
import platform
import pygame
import sounddevice as sd
from statistics import mean, stdev

# ════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ════════════════════════════════════════════════════════════════

ITERATIONS_QUICK = 1000
ITERATIONS_NORMAL = 10000
ITERATIONS_STRESS = 100000

class BenchmarkResults:
    """Almacena y formatea resultados de benchmarks."""
    
    def __init__(self):
        self.results = {}
        self.system_info = self.get_system_info()
    
    def add_result(self, test_name, time_taken, iterations, unit="ops/sec"):
        """Agrega un resultado de benchmark."""
        ops_per_sec = iterations / time_taken if time_taken > 0 else 0
        self.results[test_name] = {
            'time': time_taken,
            'iterations': iterations,
            'ops_per_sec': ops_per_sec,
            'unit': unit
        }
    
    def get_system_info(self):
        """Obtiene información del sistema."""
        return {
            'python_version': sys.version,
            'platform': platform.platform(),
            'processor': platform.processor(),
            'python_implementation': platform.python_implementation(),
        }
    
    def print_report(self):
        """Imprime reporte completo."""
        print("\n" + "="*70)
        print("AUDIO TRACKER BENCHMARK REPORT")
        print("="*70)
        
        print("\n📊 INFORMACIÓN DEL SISTEMA:")
        print(f"  Python: {self.system_info['python_version'].split()[0]}")
        print(f"  Platform: {self.system_info['platform']}")
        print(f"  Processor: {self.system_info['processor']}")
        
        try:
            print(f"  Pygame: {pygame.version.ver}")
            print(f"  Sounddevice: {sd.__version__}")
        except:
            pass
        
        print("\n🎯 RESULTADOS:")
        for test_name, data in self.results.items():
            print(f"\n  {test_name}:")
            print(f"    Tiempo total: {data['time']:.4f}s")
            print(f"    Iteraciones: {data['iterations']}")
            print(f"    Rendimiento: {data['ops_per_sec']:.2f} {data['unit']}")
        
        print("\n" + "="*70 + "\n")
    
    def compare_with(self, other_results):
        """Compara con otros resultados."""
        print("\n📈 COMPARACIÓN:")
        for test_name in self.results:
            if test_name in other_results.results:
                my_ops = self.results[test_name]['ops_per_sec']
                other_ops = other_results.results[test_name]['ops_per_sec']
                diff_pct = ((my_ops - other_ops) / other_ops) * 100
                
                symbol = "🟢" if diff_pct > 0 else "🔴"
                print(f"  {symbol} {test_name}: {diff_pct:+.2f}%")


# ════════════════════════════════════════════════════════════════
# BENCHMARKS INDIVIDUALES
# ════════════════════════════════════════════════════════════════

def benchmark_threading_lock(iterations=ITERATIONS_NORMAL):
    """Test de performance de threading.Lock."""
    lock = threading.Lock()
    
    start = time.perf_counter()
    for _ in range(iterations):
        with lock:
            pass
    end = time.perf_counter()
    
    return end - start

def benchmark_queue_operations(iterations=ITERATIONS_QUICK):
    """Test de Queue put/get performance."""
    q = queue.Queue(maxsize=256)
    
    start = time.perf_counter()
    for i in range(iterations):
        try:
            q.put_nowait(i)
            q.get_nowait()
        except:
            pass
    end = time.perf_counter()
    
    return end - start

def benchmark_audio_processing(iterations=ITERATIONS_QUICK):
    """Simula procesamiento de audio (pitch shift, pan, etc)."""
    # Crear audio dummy
    audio = np.random.rand(44100, 2).astype(np.float32)  # 1 segundo stereo
    
    start = time.perf_counter()
    for _ in range(iterations):
        # Simular operaciones típicas
        audio_temp = audio * 0.8  # Volumen
        left_gain = 0.7
        right_gain = 1.0
        audio_temp[:, 0] *= left_gain  # Pan
        audio_temp[:, 1] *= right_gain
    end = time.perf_counter()
    
    return end - start

def benchmark_pitch_shift(iterations=100):
    """Test de cambio de tono (interpolación)."""
    audio = np.random.rand(44100).astype(np.float32)
    factor = 1.2
    
    start = time.perf_counter()
    for _ in range(iterations):
        indices = np.arange(0, len(audio), 1 / factor)
        indices = np.clip(indices, 0, len(audio) - 1)
        resampled = np.interp(indices, np.arange(len(audio)), audio)
    end = time.perf_counter()
    
    return end - start

def benchmark_audio_engine_simulation(iterations=ITERATIONS_QUICK):
    """Simula el audio engine completo con cola y threads."""
    q = queue.Queue(maxsize=256)
    active_sounds = []
    lock = threading.Lock()
    stop_flag = threading.Event()
    
    def producer():
        for i in range(iterations):
            if stop_flag.is_set():
                break
            try:
                q.put_nowait({'data': np.random.rand(512, 2)})
            except:
                pass
    
    def consumer():
        while not stop_flag.is_set():
            try:
                item = q.get_nowait()
                with lock:
                    active_sounds.append(item)
                    if len(active_sounds) > 100:
                        active_sounds.pop(0)
            except:
                pass
    
    start = time.perf_counter()
    
    t1 = threading.Thread(target=producer)
    t2 = threading.Thread(target=consumer)
    
    t1.start()
    t2.start()
    
    t1.join()
    time.sleep(0.1)  # Dar tiempo al consumer
    stop_flag.set()
    t2.join(timeout=1.0)
    
    end = time.perf_counter()
    
    return end - start

def benchmark_pygame_clock(fps=60, duration=1.0):
    """Test de precisión de pygame.clock.tick()."""
    pygame.init()
    clock = pygame.time.Clock()
    
    frame_times = []
    iterations = int(fps * duration)
    
    start = time.perf_counter()
    for _ in range(iterations):
        frame_start = time.perf_counter()
        clock.tick(fps)
        frame_end = time.perf_counter()
        frame_times.append(frame_end - frame_start)
    end = time.perf_counter()
    
    total_time = end - start
    avg_frame_time = mean(frame_times)
    std_frame_time = stdev(frame_times) if len(frame_times) > 1 else 0
    
    expected_frame_time = 1.0 / fps
    jitter = std_frame_time * 1000  # en ms
    
    print(f"\n  Clock FPS={fps}:")
    print(f"    Tiempo promedio: {avg_frame_time*1000:.2f}ms (esperado: {expected_frame_time*1000:.2f}ms)")
    print(f"    Jitter: {jitter:.2f}ms")
    
    pygame.quit()
    return total_time

def benchmark_reverb_convolution(iterations=50):
    """Test de convolución (reverb)."""
    audio = np.random.rand(44100, 2).astype(np.float32)
    ir = np.random.rand(22050, 2).astype(np.float32)  # IR de 0.5s
    
    import scipy.signal
    
    start = time.perf_counter()
    for _ in range(iterations):
        wet_l = scipy.signal.fftconvolve(audio[:, 0], ir[:, 0], mode='full')
        wet_r = scipy.signal.fftconvolve(audio[:, 1], ir[:, 1], mode='full')
    end = time.perf_counter()
    
    return end - start

def benchmark_numpy_operations(iterations=ITERATIONS_QUICK):
    """Test de operaciones numpy comunes."""
    audio = np.random.rand(44100, 2).astype(np.float32)
    
    start = time.perf_counter()
    for _ in range(iterations):
        # Operaciones típicas
        audio * 0.8
        np.clip(audio, -1.0, 1.0)
        np.max(np.abs(audio))
        audio / np.max(np.abs(audio) + 1e-12)
    end = time.perf_counter()
    
    return end - start

def benchmark_multi_channel_trigger(channels=24, steps=16):
    """Simula disparo de múltiples canales (sequencer)."""
    q = queue.Queue(maxsize=256)
    
    start = time.perf_counter()
    for step in range(steps):
        for ch in range(channels):
            try:
                q.put_nowait({
                    'channel': ch,
                    'step': step,
                    'data': np.random.rand(1024, 2)
                })
            except:
                pass
    end = time.perf_counter()
    
    return end - start


# ════════════════════════════════════════════════════════════════
# SUITE COMPLETA DE BENCHMARKS
# ════════════════════════════════════════════════════════════════

def run_quick_benchmark():
    """Suite rápida de benchmarks (~5-10 segundos)."""
    print("\n🚀 Ejecutando benchmark rápido...")
    results = BenchmarkResults()
    
    # Test 1: Threading Lock
    print("  [1/7] Threading Lock...")
    time_taken = benchmark_threading_lock(ITERATIONS_QUICK)
    results.add_result("Threading Lock", time_taken, ITERATIONS_QUICK)
    
    # Test 2: Queue Operations
    print("  [2/7] Queue Operations...")
    time_taken = benchmark_queue_operations(ITERATIONS_QUICK)
    results.add_result("Queue Operations", time_taken, ITERATIONS_QUICK)
    
    # Test 3: Audio Processing
    print("  [3/7] Audio Processing...")
    time_taken = benchmark_audio_processing(100)
    results.add_result("Audio Processing", time_taken, 100)
    
    # Test 4: Pitch Shift
    print("  [4/7] Pitch Shift...")
    time_taken = benchmark_pitch_shift(50)
    results.add_result("Pitch Shift", time_taken, 50)
    
    # Test 5: Numpy Operations
    print("  [5/7] Numpy Operations...")
    time_taken = benchmark_numpy_operations(ITERATIONS_QUICK)
    results.add_result("Numpy Operations", time_taken, ITERATIONS_QUICK)
    
    # Test 6: Multi-Channel Trigger
    print("  [6/7] Multi-Channel Trigger (24ch)...")
    time_taken = benchmark_multi_channel_trigger(24, 16)
    results.add_result("Multi-Channel Trigger", time_taken, 24*16)
    
    # Test 7: Audio Engine Simulation
    print("  [7/7] Audio Engine Simulation...")
    time_taken = benchmark_audio_engine_simulation(ITERATIONS_QUICK)
    results.add_result("Audio Engine", time_taken, ITERATIONS_QUICK)
    
    return results

def run_full_benchmark():
    """Suite completa de benchmarks (~30-60 segundos)."""
    print("\n🔬 Ejecutando benchmark completo...")
    results = BenchmarkResults()
    
    # Todos los tests anteriores con más iteraciones
    print("  [1/10] Threading Lock...")
    time_taken = benchmark_threading_lock(ITERATIONS_STRESS)
    results.add_result("Threading Lock", time_taken, ITERATIONS_STRESS)
    
    print("  [2/10] Queue Operations...")
    time_taken = benchmark_queue_operations(ITERATIONS_NORMAL)
    results.add_result("Queue Operations", time_taken, ITERATIONS_NORMAL)
    
    print("  [3/10] Audio Processing...")
    time_taken = benchmark_audio_processing(ITERATIONS_QUICK)
    results.add_result("Audio Processing", time_taken, ITERATIONS_QUICK)
    
    print("  [4/10] Pitch Shift...")
    time_taken = benchmark_pitch_shift(200)
    results.add_result("Pitch Shift", time_taken, 200)
    
    print("  [5/10] Reverb Convolution...")
    time_taken = benchmark_reverb_convolution(50)
    results.add_result("Reverb Convolution", time_taken, 50)
    
    print("  [6/10] Numpy Operations...")
    time_taken = benchmark_numpy_operations(ITERATIONS_NORMAL)
    results.add_result("Numpy Operations", time_taken, ITERATIONS_NORMAL)
    
    print("  [7/10] Multi-Channel Trigger...")
    time_taken = benchmark_multi_channel_trigger(24, 16)
    results.add_result("Multi-Channel Trigger", time_taken, 24*16)
    
    print("  [8/10] Audio Engine Simulation...")
    time_taken = benchmark_audio_engine_simulation(ITERATIONS_NORMAL)
    results.add_result("Audio Engine", time_taken, ITERATIONS_NORMAL)
    
    print("  [9/10] Pygame Clock (60 FPS)...")
    time_taken = benchmark_pygame_clock(60, 2.0)
    results.add_result("Pygame Clock 60fps", time_taken, 120)
    
    print("  [10/10] Pygame Clock (10 FPS)...")
    time_taken = benchmark_pygame_clock(10, 2.0)
    results.add_result("Pygame Clock 10fps", time_taken, 20)
    
    return results

def run_stress_test():
    """Test de estrés para encontrar límites del sistema."""
    print("\n💪 Ejecutando test de estrés...")
    
    print("\n  Test 1: Máximo de triggers por segundo")
    for rate in [100, 500, 1000, 2000, 5000]:
        start = time.perf_counter()
        q = queue.Queue(maxsize=256)
        success = 0
        failed = 0
        
        for _ in range(rate):
            try:
                q.put_nowait({'data': np.random.rand(512, 2)})
                success += 1
            except:
                failed += 1
        
        end = time.perf_counter()
        time_taken = end - start
        
        print(f"    {rate} triggers/s: {success} ok, {failed} dropped ({time_taken*1000:.2f}ms)")
    
    print("\n  Test 2: Máximo de sonidos simultáneos")
    for count in [10, 50, 100, 200, 500]:
        sounds = []
        start = time.perf_counter()
        
        for i in range(count):
            sounds.append((np.random.rand(1024, 2), 44100, 0))
        
        # Simular procesamiento
        total = np.zeros((512, 2))
        for audio, sr, pos in sounds:
            chunk = audio[pos:pos+512]
            if len(chunk) < 512:
                chunk = np.pad(chunk, ((0, 512-len(chunk)), (0, 0)))
            total += chunk
        
        end = time.perf_counter()
        print(f"    {count} sonidos: {(end-start)*1000:.2f}ms por callback")


# ════════════════════════════════════════════════════════════════
# INTERFACE PRINCIPAL
# ════════════════════════════════════════════════════════════════

def main():
    """Interface principal del módulo de benchmark."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║         AUDIO TRACKER BENCHMARK SUITE                     ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    print("Selecciona tipo de benchmark:")
    print("  1) Quick (5-10 segundos)")
    print("  2) Full (30-60 segundos)")
    print("  3) Stress Test")
    print("  4) Todos")
    
    choice = input("\nOpción [1]: ").strip() or "1"
    
    if choice == "1":
        results = run_quick_benchmark()
        results.print_report()
    
    elif choice == "2":
        results = run_full_benchmark()
        results.print_report()
    
    elif choice == "3":
        run_stress_test()
    
    elif choice == "4":
        results_quick = run_quick_benchmark()
        results_quick.print_report()
        
        input("\nPresiona Enter para continuar con benchmark completo...")
        results_full = run_full_benchmark()
        results_full.print_report()
        
        input("\nPresiona Enter para continuar con stress test...")
        run_stress_test()
    
    print("\n✅ Benchmark completado!")


if __name__ == "__main__":
    main()