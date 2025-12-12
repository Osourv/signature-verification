# API Documentation - Signature Verification System

## Base URL

```
http://localhost:8000
```

## Endpoints

### 1. Root Endpoint

#### GET `/`

Returns basic information about the API.

**Response**:
```json
{
  "message": "Signature Verification API",
  "version": "1.0.0",
  "endpoints": {
    "verify": "/verify",
    "health": "/health"
  }
}
```

---

### 2. Health Check

#### GET `/health`

Check if the API and model are loaded correctly.

**Response**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "threshold": 0.5
}
```

---

### 3. Verify Signatures (Main Endpoint)

#### POST `/verify`

Verify two signature images and get similarity score.

**Request**:

```bash
curl -X POST http://localhost:8000/verify \
  -F "file1=@signature1.png" \
  -F "file2=@signature2.png" \
  -F "threshold=0.5"
```

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| file1 | File | ✓ | First signature image (PNG, JPG, BMP) |
| file2 | File | ✓ | Second signature image (PNG, JPG, BMP) |
| threshold | Float | ✗ | Similarity threshold (0-1), default: 0.5 |

**Response (200 OK)**:

```json
{
  "score": 0.87,
  "decision": "genuine",
  "threshold": 0.5,
  "confidence": 0.87
}
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| score | Float | Similarity score (0.0 to 1.0) |
| decision | String | "genuine" or "forged" |
| threshold | Float | Threshold used for decision |
| confidence | Float | Confidence level (0.0 to 1.0) |

**Error Responses**:

```json
{
  "detail": "Please select both signature images"
}
```

Status Code: 400 - Bad Request

```json
{
  "detail": "Model not loaded. Please train the model first."
}
```

Status Code: 500 - Internal Server Error

---

### 4. Batch Verify Signatures

#### POST `/verify-batch`

Verify multiple signature pairs in one request.

**Request**:

```bash
curl -X POST http://localhost:8000/verify-batch \
  -F "files=@sig1.png" \
  -F "files=@sig2.png" \
  -F "files=@sig3.png" \
  -F "files=@sig4.png"
```

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| files | List[File] | ✓ | List of images (even number required) |

**Response (200 OK)**:

```json
{
  "results": [
    {
      "pair_index": 0,
      "file1": "sig1.png",
      "file2": "sig2.png",
      "score": 0.87,
      "decision": "genuine"
    },
    {
      "pair_index": 1,
      "file1": "sig3.png",
      "file2": "sig4.png",
      "score": 0.23,
      "decision": "forged"
    }
  ]
}
```

---

### 5. Model Information

#### GET `/info`

Get detailed information about the loaded model.

**Response**:

```json
{
  "model_name": "Siamese CNN",
  "input_shape": [128, 128, 1],
  "output": "Similarity score (0-1)",
  "architecture": "3 Conv blocks + Embedding layer",
  "loss_function": "Binary crossentropy",
  "threshold": 0.5
}
```

---

## Request Examples

### Python Example

```python
import requests

# Single verification
response = requests.post(
    'http://localhost:8000/verify',
    files={
        'file1': open('signature1.png', 'rb'),
        'file2': open('signature2.png', 'rb')
    },
    data={'threshold': 0.5}
)

result = response.json()
print(f"Decision: {result['decision']}")
print(f"Score: {result['score']:.4f}")
print(f"Confidence: {result['confidence']:.1%}")
```

### JavaScript Example

```javascript
async function verifySig natures(file1, file2) {
  const formData = new FormData();
  formData.append('file1', file1);
  formData.append('file2', file2);
  formData.append('threshold', 0.5);

  const response = await fetch('http://localhost:8000/verify', {
    method: 'POST',
    body: formData
  });

  const result = await response.json();
  console.log(`Decision: ${result.decision}`);
  console.log(`Score: ${result.score.toFixed(4)}`);
  console.log(`Confidence: ${(result.confidence * 100).toFixed(1)}%`);
}
```

### cURL Example

```bash
# Verify two signatures
curl -X POST http://localhost:8000/verify \
  -F "file1=@sig1.png" \
  -F "file2=@sig2.png" \
  -F "threshold=0.5" \
  -H "Accept: application/json"

# With pretty JSON output
curl -X POST http://localhost:8000/verify \
  -F "file1=@sig1.png" \
  -F "file2=@sig2.png" \
  | python -m json.tool
```

---

## Response Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid input files or parameters |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Model not loaded or processing error |

---

## Thresholding Guide

### Understanding the Threshold

The threshold determines the decision boundary:

- **Score ≥ Threshold**: Decision = "genuine"
- **Score < Threshold**: Decision = "forged"

### Common Threshold Values

| Threshold | Interpretation | Use Case |
|-----------|-----------------|----------|
| 0.3 | Very lenient | High false positive rate |
| 0.5 | Balanced | Default, balanced accuracy |
| 0.7 | Strict | Low false positive rate |
| 0.9 | Very strict | Only very similar signatures |

### Adjusting Threshold

```python
# More lenient (accept more genuine as genuine)
response = requests.post(url, files=files, data={'threshold': 0.3})

# More strict (reject more genuine as forged)
response = requests.post(url, files=files, data={'threshold': 0.7})
```

---

## Interactive API Documentation

Once the backend is running, visit:

```
http://localhost:8000/docs
```

This provides Swagger UI for interactive testing of all endpoints.

Alternative ReDoc documentation:
```
http://localhost:8000/redoc
```

---

## Error Handling

### Handle API Errors

```python
import requests

try:
    response = requests.post(
        'http://localhost:8000/verify',
        files={'file1': f1, 'file2': f2},
        timeout=30
    )
    response.raise_for_status()
    
    result = response.json()
    print(f"Success: {result['decision']}")
    
except requests.exceptions.ConnectionError:
    print("Error: Cannot connect to API server")
except requests.exceptions.Timeout:
    print("Error: Request timeout")
except requests.exceptions.HTTPError as e:
    print(f"Error: {e.response.status_code} - {e.response.json()['detail']}")
except Exception as e:
    print(f"Error: {str(e)}")
```

---

## Rate Limiting

Currently, there is no rate limiting implemented. In production, consider adding:

- Request rate limiting
- API key authentication
- Request size limits

---

## Performance Notes

- Average response time: 1-3 seconds
- Maximum file size: 10 MB (recommended)
- Optimal image format: PNG (lossless)

---

For more information, see [README.md](./README.md) and [INSTALLATION.md](./INSTALLATION.md)
