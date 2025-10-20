import httpx
from config import paths
import os, json

INTROSPECTION_QUERY = {
    "query": """
    query IntrospectionQuery {
      __schema {
        queryType { name }
        mutationType { name }
        subscriptionType { name }
        types {
          kind
          name
          fields {
            name
            args {
              name
              type {
                name
                kind
                ofType {
                  name
                  kind
                }
              }
            }
            type {
              name
              kind
              ofType {
                name
                kind
              }
            }
          }
        }
      }
    }
    """
}

INTROSPECTION_QUERY_ADVANCE = {
    "query": """
    query IntrospectionQuery {
      __schema {
        queryType { name }
        mutationType { name }
        subscriptionType { name }
        types {
          ...FullType
        }
        directives {
          name
          description
          locations
          args {
            ...InputValue
          }
        }
      }
    }

    fragment FullType on __Type {
      kind
      name
      description
      fields(includeDeprecated: true) {
        name
        description
        args {
          ...InputValue
        }
        type {
          ...TypeRef
        }
        isDeprecated
        deprecationReason
      }
      inputFields {
        ...InputValue
      }
      interfaces {
        ...TypeRef
      }
      enumValues(includeDeprecated: true) {
        name
        description
        isDeprecated
        deprecationReason
      }
      possibleTypes {
        ...TypeRef
      }
    }

    fragment InputValue on __InputValue {
      name
      description
      type { ...TypeRef }
      defaultValue
    }

    fragment TypeRef on __Type {
      kind
      name
      ofType {
        kind
        name
        ofType {
          kind
          name
          ofType {
            kind
            name
          }
        }
      }
    }
    """
}


def get_schema(url, headers, verify=True):
    try:
        with httpx.Client(
            http2=True, headers=headers, timeout=10, verify=verify
        ) as client:
            response = client.post(url, json=INTROSPECTION_QUERY)
            if response.status_code == 200 and "__schema" in response.text:
                return response.json()["data"]["__schema"]
            else:
                print(f"[❌] Error al ejecutar introspección: {response.status_code}")
                return None
    except Exception as e:
        print(f"[💥] Excepción durante introspección: {e}")
        return None


def save_schema_to_file(schema_data, output_path=paths.INTROSPECTION_FILE):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"__schema": schema_data}, f, indent=2, ensure_ascii=False)
    print(f"[✅] Introspección guardada correctamente en {output_path}")
