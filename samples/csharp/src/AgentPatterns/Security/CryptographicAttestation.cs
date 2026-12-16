using System.Security.Cryptography;
using System.Text;

namespace AgentPatterns.Security;

public record AttestedArtifact(
    string AgentId,
    string Payload,
    DateTimeOffset IssuedAt,
    string SignatureHex);

/// <summary>
/// Cryptographic Attestation pattern: signs agent outputs using HMAC-SHA256
/// and verifies provenance with constant-time comparison to detect tampering.
/// </summary>
public class CryptographicAttestor
{
    private readonly byte[] _secretKey;

    public CryptographicAttestor(string secretKey)
    {
        if (string.IsNullOrEmpty(secretKey))
            throw new ArgumentException("Secret key must not be empty.", nameof(secretKey));
        _secretKey = Encoding.UTF8.GetBytes(secretKey);
    }

    public AttestedArtifact Sign(string agentId, string payload, DateTimeOffset? issuedAt = null)
    {
        var timestamp = issuedAt ?? DateTimeOffset.UtcNow;
        var signature = ComputeHmacHex(agentId, payload, timestamp);
        return new AttestedArtifact(agentId, payload, timestamp, signature);
    }

    public bool Verify(AttestedArtifact artifact)
    {
        var expectedHex = ComputeHmacHex(artifact.AgentId, artifact.Payload, artifact.IssuedAt);
        var expectedBytes = Encoding.UTF8.GetBytes(expectedHex);
        var actualBytes = Encoding.UTF8.GetBytes(artifact.SignatureHex);
        return CryptographicOperations.FixedTimeEquals(expectedBytes, actualBytes);
    }

    private string ComputeHmacHex(string agentId, string payload, DateTimeOffset issuedAt)
    {
        var canonical = $"{agentId}|{issuedAt.ToUnixTimeMilliseconds()}|{payload}";
        using var hmac = new HMACSHA256(_secretKey);
        var hash = hmac.ComputeHash(Encoding.UTF8.GetBytes(canonical));
        return Convert.ToHexString(hash);
    }
}
