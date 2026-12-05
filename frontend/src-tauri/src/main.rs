#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::Manager;
use tauri_plugin_shell::ShellExt;

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            let data_dir = app.path().app_data_dir()?;
            std::fs::create_dir_all(&data_dir)?;
            let data_dir = data_dir.to_string_lossy().to_string();

            let (mut events, _child) = app
                .shell()
                .sidecar("orchestra-backend")?
                .env("ORCHESTRA_DATA_DIR", data_dir)
                .args(["--desktop"])
                .spawn()?;

            tauri::async_runtime::spawn(async move {
                use tauri_plugin_shell::process::CommandEvent;
                while let Some(event) = events.recv().await {
                    if let CommandEvent::Terminated(payload) = event {
                        eprintln!("ORCHESTRA backend stopped: {:?}", payload);
                        break;
                    }
                }
            });
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running ORCHESTRA AI");
}
