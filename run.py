import os
import sys
import subprocess

def print_banner():
    print("==================================================")
    print("  VAHAN AI - ASR BENCHMARKING PIPELINE LAUNCHER   ")
    print("==================================================")

def main():
    print_banner()
    print("Please select an option:")
    print("1. Run Benchmarks (src/benchmark.py)")
    print("2. Setup Local FFmpeg Binaries (src/download_ffmpeg.py)")
    print("3. View Aggregate Summary Report (results/benchmark_summary_report.md)")
    print("4. Exit")
    
    try:
        choice = input("\nEnter choice (1-4): ").strip()
    except KeyboardInterrupt:
        print("\nExiting. Thank you!")
        sys.exit(0)
    
    if choice == '1':
        print("\nWhich models would you like to run?")
        print("1. Run All Models (Local + Cloud)")
        print("2. Run Local Models Only (Whisper Local Tiny/Base/Small)")
        print("3. Run Cloud Models Only (Deepgram + OpenAI + Google)")
        print("4. Back to Main Menu")
        
        try:
            mode_choice = input("\nEnter choice (1-4): ").strip()
        except KeyboardInterrupt:
            print("\nExiting. Thank you!")
            sys.exit(0)
            
        mode = "all"
        if mode_choice == '1':
            mode = "all"
        elif mode_choice == '2':
            mode = "local"
        elif mode_choice == '3':
            mode = "cloud"
        elif mode_choice == '4':
            return
        else:
            print("\nInvalid choice, running all models by default.")
            mode = "all"
            
        print(f"\nLaunching benchmark pipeline (Mode: {mode})...")
        # Check if virtualenv python is available, if not use global
        python_exe = os.path.join(".venv", "Scripts", "python.exe")
        if not os.path.exists(python_exe):
            python_exe = sys.executable
            
        subprocess.run([python_exe, "src/benchmark.py", "--mode", mode])
    elif choice == '2':
        print("\nLaunching FFmpeg installer...")
        python_exe = os.path.join(".venv", "Scripts", "python.exe")
        if not os.path.exists(python_exe):
            python_exe = sys.executable
            
        subprocess.run([python_exe, "src/download_ffmpeg.py"])
    elif choice == '3':
        report_path = os.path.join("results", "benchmark_summary_report.md")
        if os.path.exists(report_path):
            with open(report_path, "r", encoding="utf-8") as f:
                print("\n==================================================")
                print("LATEST AUTOMATED SUMMARY REPORT")
                print("==================================================\n")
                print(f.read())
                print("==================================================")
        else:
            print("\nError: Summary report not found. Please run the benchmarks first (Option 1).")
    elif choice == '4':
        print("\nExiting. Thank you!")
    else:
        print("\nInvalid choice. Exiting.")

if __name__ == "__main__":
    main()
