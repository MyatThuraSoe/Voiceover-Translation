/*
 * RecapUpgrade License Key Generator (Java)
 *
 * Generates license keys bound to a customer's Machine ID.
 * Uses the same HMAC-SHA256 algorithm and DEVELOPER_SECRET as the
 * packaged RecapUpgrade app, so keys generated here will validate
 * in the shipped .exe.
 *
 * Build:
 *   javac key_generator/KeyGenerator.java
 * Run:
 *   java -cp key_generator KeyGenerator
 *   or double-click key_generator/RunKeyGenerator.bat
 */

import java.awt.*;
import java.awt.event.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.InvalidKeyException;
import java.security.NoSuchAlgorithmException;
import java.text.SimpleDateFormat;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import javax.swing.*;
import javax.swing.border.*;

public class KeyGenerator extends JFrame {

    // Must match app/license_core.py DEVELOPER_SECRET exactly
    private static final String RECORDS_FILE = "key_generator/records.json";

    private JTextField machineIdField;
    private JTextField licenseKeyField;
    private JTextArea recordsArea;
    private JLabel statusLabel;

    public KeyGenerator() {
        super("RecapUpgrade License Key Generator");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setSize(850, 600);
        setMinimumSize(new Dimension(700, 500));
        setLocationRelativeTo(null);
        initUI();
    }

    private void initUI() {
        JPanel root = new JPanel(new BorderLayout(10, 10));
        root.setBorder(new EmptyBorder(15, 15, 15, 15));

        // Header panel
        JPanel headerPanel = new JPanel(new BorderLayout());
        headerPanel.setBorder(new EmptyBorder(0, 0, 15, 0));
        JLabel title = new JLabel("RecapUpgrade License Key Generator");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        title.setForeground(new Color(33, 37, 41));
        JLabel subtitle = new JLabel("Generate license keys for customers");
        subtitle.setFont(new Font("Segoe UI", Font.PLAIN, 13));
        subtitle.setForeground(new Color(108, 117, 125));
        JPanel titleBox = new JPanel(new BorderLayout());
        titleBox.add(title, BorderLayout.NORTH);
        titleBox.add(subtitle, BorderLayout.SOUTH);
        headerPanel.add(titleBox, BorderLayout.WEST);
        root.add(headerPanel, BorderLayout.NORTH);

        // Main content panel
        JPanel content = new JPanel(new BorderLayout(15, 15));

        // Input panel (left side)
        JPanel inputPanel = new JPanel(new GridBagLayout());
        inputPanel.setBorder(BorderFactory.createCompoundBorder(
            BorderFactory.createTitledBorder("Generate License Key"),
            new EmptyBorder(10, 10, 10, 10)));

        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(8, 8, 8, 8);
        gbc.anchor = GridBagConstraints.WEST;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;

        // Machine ID label and field
        JLabel midLabel = new JLabel("Machine ID:");
        midLabel.setFont(new Font("Segoe UI", Font.PLAIN, 13));
        gbc.gridx = 0; gbc.gridy = 0;
        gbc.anchor = GridBagConstraints.WEST;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        inputPanel.add(midLabel, gbc);

        machineIdField = new JTextField(35);
        machineIdField.setFont(new Font("Consolas", Font.PLAIN, 14));
        gbc.gridx = 0; gbc.gridy = 1; gbc.gridwidth = 1;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        inputPanel.add(machineIdField, gbc);

        // Generate button
        JButton generateBtn = new JButton("Generate License Key");
        generateBtn.setFont(new Font("Segoe UI", Font.BOLD, 13));
        generateBtn.setBackground(new Color(0, 123, 255));
        generateBtn.setForeground(Color.WHITE);
        generateBtn.setFocusPainted(false);
        generateBtn.setCursor(new Cursor(Cursor.HAND_CURSOR));
        gbc.gridx = 0; gbc.gridy = 2; gbc.gridwidth = 1;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        inputPanel.add(generateBtn, gbc);

        // License key label and field
        JLabel keyLabel = new JLabel("License Key:");
        keyLabel.setFont(new Font("Segoe UI", Font.PLAIN, 13));
        gbc.gridx = 0; gbc.gridy = 3; gbc.gridwidth = 1;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        inputPanel.add(keyLabel, gbc);

        licenseKeyField = new JTextField(35);
        licenseKeyField.setFont(new Font("Consolas", Font.BOLD, 14));
        licenseKeyField.setEditable(false);
        licenseKeyField.setBackground(new Color(248, 249, 250));
        gbc.gridx = 0; gbc.gridy = 4; gbc.gridwidth = 1;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        inputPanel.add(licenseKeyField, gbc);

        // Copy button
        JButton copyBtn = new JButton("Copy to Clipboard");
        copyBtn.setFont(new Font("Segoe UI", Font.PLAIN, 13));
        copyBtn.setBackground(new Color(233, 236, 239));
        copyBtn.setFocusPainted(false);
        copyBtn.setCursor(new Cursor(Cursor.HAND_CURSOR));
        gbc.gridx = 0; gbc.gridy = 5; gbc.gridwidth = 1;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        inputPanel.add(copyBtn, gbc);

        content.add(inputPanel, BorderLayout.WEST);

        // Records panel (right side)
        JPanel recordsPanel = new JPanel(new BorderLayout(10, 10));
        recordsPanel.setBorder(BorderFactory.createTitledBorder("Saved Keys"));

        recordsArea = new JTextArea(10, 30);
        recordsArea.setEditable(false);
        recordsArea.setFont(new Font("Consolas", Font.PLAIN, 12));
        recordsArea.setBackground(new Color(248, 249, 250));
        JScrollPane scrollPane = new JScrollPane(recordsArea);
        scrollPane.setPreferredSize(new Dimension(300, 200));
        recordsPanel.add(scrollPane, BorderLayout.CENTER);

        JPanel recBtns = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 5));
        JButton refreshBtn = new JButton("Refresh");
        JButton clearBtn = new JButton("Clear All");
        refreshBtn.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        clearBtn.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        recBtns.add(refreshBtn);
        recBtns.add(clearBtn);
        recordsPanel.add(recBtns, BorderLayout.SOUTH);

        content.add(recordsPanel, BorderLayout.CENTER);

        root.add(content, BorderLayout.CENTER);

        // Status bar
        JPanel statusPanel = new JPanel(new BorderLayout());
        statusPanel.setBorder(new EmptyBorder(10, 0, 0, 0));
        statusLabel = new JLabel("Ready");
        statusLabel.setFont(new Font("Segoe UI", Font.PLAIN, 11));
        statusLabel.setForeground(new Color(108, 117, 125));
        statusPanel.add(statusLabel, BorderLayout.WEST);
        root.add(statusPanel, BorderLayout.SOUTH);

        setContentPane(root);

        // Actions
        generateBtn.addActionListener(e -> generateKey());
        machineIdField.addActionListener(e -> generateKey());
        copyBtn.addActionListener(e -> copyKey());
        refreshBtn.addActionListener(e -> loadRecords());
        clearBtn.addActionListener(e -> clearRecords());

        loadRecords();
    }

    private void generateKey() {
        String mid = machineIdField.getText().trim();
        if (mid.isEmpty()) {
            JOptionPane.showMessageDialog(this,
                "Please enter a Machine ID.", "Missing Input", JOptionPane.WARNING_MESSAGE);
            machineIdField.requestFocus();
            return;
        }
        String key = generateLicenseKey(mid);
        licenseKeyField.setText(key);
        statusLabel.setText("Key generated successfully");
        statusLabel.setForeground(new Color(40, 167, 69));
    }

    private void copyKey() {
        String key = licenseKeyField.getText().trim();
        if (key.isEmpty()) {
            JOptionPane.showMessageDialog(this,
                "No key to copy.", "Nothing to Copy", JOptionPane.WARNING_MESSAGE);
            return;
        }
        try {
            java.awt.Toolkit.getDefaultToolkit().getSystemClipboard()
                .setContents(new java.awt.datatransfer.StringSelection(key), null);
            statusLabel.setText("Key copied to clipboard");
            statusLabel.setForeground(new Color(40, 167, 69));
        } catch (Exception e) {
            JOptionPane.showMessageDialog(this,
                "Failed to copy to clipboard.", "Copy Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void saveRecord() {
        String mid = machineIdField.getText().trim();
        String key = licenseKeyField.getText().trim();
        if (mid.isEmpty() || key.isEmpty()) {
            JOptionPane.showMessageDialog(this,
                "Generate a key first.", "Nothing to Save", JOptionPane.WARNING_MESSAGE);
            return;
        }
        String normalizedMid = normalizeMachineId(mid);
        String normalizedKey = key.replace("-", "").toUpperCase();
        String timestamp = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(new Date());

        File dir = new File("key_generator");
        if (!dir.exists()) dir.mkdirs();
        File file = new File(dir, "records.json");

        StringBuilder sb = new StringBuilder();
        sb.append("[\n");
        boolean first = true;
        try (BufferedReader br = new BufferedReader(new FileReader(file))) {
            String line;
            while ((line = br.readLine()) != null) {
                line = line.trim();
                if (!line.isEmpty() && !line.equals("[") && !line.equals("]")) {
                    if (!first) sb.append(",\n");
                    sb.append("  ").append(line);
                    first = false;
                }
            }
        } catch (IOException ignored) {
            // file doesn't exist yet
        }
        sb.append(",\n  {\n");
        sb.append("    \"date\": \"").append(timestamp).append("\",\n");
        sb.append("    \"machine_id\": \"").append(normalizedMid).append("\",\n");
        sb.append("    \"license_key\": \"").append(normalizedKey).append("\"\n");
        sb.append("  }\n]");

        try (BufferedWriter bw = new BufferedWriter(new FileWriter(file))) {
            bw.write(sb.toString());
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this,
                "Failed to save record: " + ex.getMessage(), "Save Error", JOptionPane.ERROR_MESSAGE);
            return;
        }
        loadRecords();
        JOptionPane.showMessageDialog(this,
            "Record saved to key_generator/records.json.", "Saved", JOptionPane.INFORMATION_MESSAGE);
    }

    private void loadRecords() {
        File file = new File("key_generator/records.json");
        StringBuilder sb = new StringBuilder();
        try (BufferedReader br = new BufferedReader(new FileReader(file))) {
            String line;
            while ((line = br.readLine()) != null) {
                sb.append(line).append("\n");
            }
        } catch (IOException ignored) {
            sb.append("(no records yet)\n");
        }
        recordsArea.setText(sb.toString());
    }

    private void clearRecords() {
        int confirm = JOptionPane.showConfirmDialog(this,
            "Clear all saved records?", "Clear Records", JOptionPane.YES_NO_OPTION);
        if (confirm == JOptionPane.YES_OPTION) {
            File file = new File("key_generator/records.json");
            if (file.exists()) file.delete();
            recordsArea.setText("(no records yet)\n");
        }
    }

    private String normalizeMachineId(String mid) {
        String s = mid.replace("-", "").toUpperCase();
        // Strip leading "RU" if present
        if (s.startsWith("RU") && s.length() > 2) {
            s = s.substring(2);
        }
        return s;
    }

    private String generateLicenseKey(String machineId) {
        try {
            String secret = System.getenv("RECAP_LICENSE_SECRET");
            if (secret == null || secret.isEmpty()) {
                throw new RuntimeException("RECAP_LICENSE_SECRET environment variable not set");
            }
            Mac mac = Mac.getInstance("HmacSHA256");
            SecretKeySpec keySpec = new SecretKeySpec(
                secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
            mac.init(keySpec);
            byte[] hmac = mac.doFinal(machineId.getBytes(StandardCharsets.UTF_8));

            StringBuilder hex = new StringBuilder();
            for (byte b : hmac) {
                hex.append(String.format("%02x", b & 0xFF));
            }
            String hexStr = hex.toString();

            // Format as RU-XXXX-XXXX-XXXX-XXXX (first 16 hex chars)
            StringBuilder key = new StringBuilder("RU-");
            for (int i = 0; i < 16; i += 4) {
                if (i > 0) key.append("-");
                key.append(hexStr, i, i + 4);
            }
            return key.toString().toUpperCase();
        } catch (NoSuchAlgorithmException | InvalidKeyException e) {
            throw new RuntimeException("HMAC-SHA256 failed: " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            KeyGenerator gen = new KeyGenerator();
            gen.setVisible(true);
        });
    }
}
