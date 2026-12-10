import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { Stack } from "expo-router";

const API_BASE_URL =
  process.env.EXPO_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1";

interface HealthState {
  status: string;
  database: string;
  integration_mode: string;
}

export default function FarmerHomeScreen() {
  const [health, setHealth] = useState<HealthState | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const checkHealth = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE_URL}/health/`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = (await res.json()) as HealthState;
      setHealth(json);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Network error");
      setHealth(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void checkHealth();
  }, []);

  return (
    <View style={styles.container}>
      <Stack.Screen options={{ title: "CropHive Farmer" }} />
      <Text style={styles.heading}>CropHive Mobile</Text>
      <Text style={styles.subtitle}>
        Low-bandwidth Farmer & Transporter Companion (SIH26033)
      </Text>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Backend Connection</Text>
        {loading && <ActivityIndicator size="small" color="#1B4332" />}
        {error && <Text style={styles.errorText}>Offline / Unreachable: {error}</Text>}
        {health && (
          <View>
            <Text style={styles.statusText}>API: {health.status.toUpperCase()}</Text>
            <Text style={styles.metaText}>Database: {health.database}</Text>
            <Text style={styles.metaText}>Mode: {health.integration_mode}</Text>
          </View>
        )}

        <Pressable style={styles.button} onPress={() => void checkHealth()}>
          <Text style={styles.buttonText}>Refresh Status</Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#F8F7F4",
    padding: 20,
  },
  heading: {
    fontSize: 24,
    fontWeight: "700",
    color: "#1B4332",
  },
  subtitle: {
    marginTop: 4,
    fontSize: 14,
    color: "#6B5B45",
  },
  card: {
    marginTop: 20,
    backgroundColor: "#FFFFFF",
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "#E2DFD7",
    padding: 16,
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: "600",
    color: "#1C241E",
    marginBottom: 10,
  },
  statusText: {
    fontSize: 15,
    fontWeight: "600",
    color: "#1B4332",
  },
  metaText: {
    fontSize: 13,
    color: "#5C665E",
    marginTop: 2,
  },
  errorText: {
    fontSize: 13,
    color: "#B45309",
  },
  button: {
    marginTop: 14,
    backgroundColor: "#1B4332",
    paddingVertical: 12,
    paddingHorizontal: 16,
    borderRadius: 8,
    alignItems: "center",
  },
  buttonText: {
    color: "#FFFFFF",
    fontSize: 15,
    fontWeight: "600",
  },
});
