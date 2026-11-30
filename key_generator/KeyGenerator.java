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
 */
package key_generator;

import java.awt.BorderLayout;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.InvalidKeyException;
import java.security.NoSuchAlgorithmException;
import java.text.SimpleDateFormat;
import java.util.Date;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;
import javax.swing.SwingUtilities;
import javax.swing.border.EmptyBorder;

public class KeyGenerator extends JFrame {

    // Must match app/license_core.py DEVELOPER_SECRET exactly
    private static final String DEVELOPER_SECRET = "recap-upgrade-v1-license-secret-change-me";
    private static final String RECORDS_FILE = "key_generator/records.json";

    private JTextField machineIdField;
    private JTextField licenseKeyField;
    private JTextArea recordsArea;

    public KeyGenerator() {
        super("RecapUpgrade License Key Generator");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setSize(700, 500);
        setLocationRelativeTo(null);
        initUI();
    }

    private void initUI() {
        JPanel root = new JPanel(new BorderLayout(10, 10));
        root.setBorder(new EmptyBorder(12, 12, 12, 12));

        // Header
        JLabel title = new JLabel("RecapUpgrade License Key Generator");
        title.setFont(new Font("Segoe UI", Font.BOLD, 16));
        root.add(title, BorderLayout.NORTH);

        // Input panel
        JPanel input = new JPanel(new GridBagLayout());
        input.setBorder(BorderFactory.createTitledBorder("Generate Key"));

        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(6, 6, 6, 6);
        gbc.anchor = GridBagConstraints.WEST;

        // Machine ID
        gbc.gridx = 0; gbc.gridy = 0;
        input.add(new JLabel("Machine ID:"), gbc);
        machineIdField = new JTextField(30);
        gbc.gridx = 1; gbc.gridy = 0; gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        input.add(machineIdField, gbc);

        // Generate button
        JButton generateBtn = new JButton("Generate");
        gbc.gridx = 2; gbc.gridy = 0; gbc.fill = GridBagConstraints.NONE;
        gbc.weightx = 0.0;
        input.add(generateBtn, gbc);

        // License Key
        gbc.gridx = 0; gbc.gridy = 1; gbc.fill = GridBagConstraints.NONE;
        gbc.weightx = 0.0;
        input.add(new JLabel("License Key:"), gbc);
        licenseKeyField = new JTextField(30);
        licenseKeyField.setEditable(false);
        gbc.gridx = 1; gbc.gridy = 1; gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.weightx = 1.0;
        input.add(licenseKeyField, gbc);
        JButton copyBtn = new JButton("Copy");
        gbc.gridx = 2; gbc.gridy = 1; gbc.fill = GridBagConstraints.NONE;
        gbc.weightx = 0.0;
        input.add(copyBtn, gbc);

        root.add(input, BorderLayout.CENTER);

        // Records panel
        JPanel recordsPanel = new JPanel(new BorderLayout(6, 6));
        recordsPanel.setBorder(BorderFactory.createTitledBorder("Saved Records"));
        recordsArea = new JTextArea(10, 40);
        recordsArea.setEditable(false);
        recordsArea.setFont(new Font("Consolas", Font.PLAIN, 12));
        recordsPanel.add(new JScrollPane(recordsArea), BorderLayout.CENTER);

        JPanel recBtns = new JPanel(new FlowLayout(FlowLayout.LEFT));
        JButton refreshBtn = new JButton("Refresh");
        JButton clearBtn = new JButton("Clear Records");
        recBtns.add(refreshBtn);
        recBtns.add(clearBtn);
        recordsPanel.add(recBtns, BorderLayout.SOUTH);

        root.add(recordsPanel, BorderLayout.SOUTH);

        setContentPane(root);

        // Actions
        generateBtn.addActionListener(new ActionListener() {
            @Override public void actionPerformed(ActionEvent e) {
                generateKey();
            }
        });
        machineIdField.addActionListener(new ActionListener() {
            @Override public void actionPerformed(ActionEvent e) {
                generateKey();
            }
        });
        copyBtn.addActionListener(new ActionListener() {
            @Override public void actionPerformed(ActionEvent e) {
                copyKey();
            }
        });
        refreshBtn.addActionListener(new ActionListener() {
            @Override public void actionPerformed(ActionEvent e) {
                loadRecords();
            }
        });
        clearBtn.addActionListener(new ActionListener() {
            @Override public void actionPerformed(ActionEvent e) {
                clearRecords();
            }
        });

        loadRecords();
    }

    private void generateKey() {
        String mid = machineIdField.getText().trim();
        if (mid.isEmpty()) {
            JOptionPane.showMessageDialog(this,
                "Please enter a Machine ID.", "Missing Input", JOptionPane.WARNING_MESSAGE);
            return;
        }
        String key = generateLicenseKey(mid);
        licenseKeyField.setText(key);
    }

    private void copyKey() {
        String key = licenseKeyField.getText().trim();
        if (key.isEmpty()) {
            JOptionPane.showMessageDialog(this,
                "No key to copy.", "Nothing to Copy", JOptionPane.WARNING_MESSAGE);
            return;
        }
        java.awt.Toolkit.getDefaultToolkit().getSystemClipboard()
            .setContents(new java.awt.datatransfer.StringSelection(key), null);
        JOptionPane.showMessageDialog(this,
            "Key copied to clipboard.", "Copied", JOptionPane.INFORMATION_MESSAGE);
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
            Mac mac = Mac.getInstance("HmacSHA256");
            SecretKeySpec keySpec = new SecretKeySpec(
                DEVELOPER_SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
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
            throw new RuntimeException("HMAC-SHA256 failed", e);
        }
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(new Runnable() {
            @Override public void run() {
                KeyGenerator gen = new KeyGenerator();
                gen.setVisible(true);
            }
        });
    }
}
